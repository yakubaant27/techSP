import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager, suppress

import jwt
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.api.database import get_session_factory
from app.models.subscription import Subscription
from app.models.user import User
from app.notifications.publisher import QUEUE, rabbitmq_url

logger = logging.getLogger("bandwave.notification_service")


class Connections:
    def __init__(self):
        self.by_user: dict[int, set[WebSocket]] = {}

    async def add(self, user_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.by_user.setdefault(user_id, set()).add(websocket)

    def remove(self, user_id: int, websocket: WebSocket) -> None:
        connections = self.by_user.get(user_id)
        if connections is not None:
            connections.discard(websocket)
            if not connections:
                self.by_user.pop(user_id, None)

    async def send(self, user_id: int, notification: dict) -> int:
        delivered = 0
        for websocket in tuple(self.by_user.get(user_id, ())):
            try:
                await websocket.send_json(notification)
                delivered += 1
            except Exception:
                self.remove(user_id, websocket)
                logger.warning("WebSocket disconnected during delivery, user_id=%s", user_id)
        return delivered


connections = Connections()
consumer_ready = asyncio.Event()


def authenticated_user_id(token: str) -> int | None:
    try:
        claims = jwt.decode(token, os.getenv("JWT_SECRET_KEY", ""), algorithms=["HS256"])
        if claims.get("role") != "user":
            return None
        user_id = int(claims["sub"])
        with get_session_factory()() as session:
            user = session.get(User, user_id)
            return user_id if user is not None and user.is_active else None
    except (jwt.PyJWTError, ValueError, KeyError, TypeError):
        return None


def subscriber_ids(artist_id: int) -> list[int]:
    with get_session_factory()() as session:
        query = (
            select(Subscription.user_id)
            .join(User, User.id == Subscription.user_id)
            .where(Subscription.artist_id == artist_id, User.is_active.is_(True))
        )
        return list(session.scalars(query).all())


async def process_event(event: dict) -> int:
    if event.get("event") != "new_release":
        logger.warning("Ignored unsupported event: %s", event.get("event"))
        return 0
    artist_id = int(event["artist_id"])
    release_id = int(event["release_id"])
    title = str(event["title"])
    user_ids = await asyncio.to_thread(subscriber_ids, artist_id)
    notification = {
        "type": "new_release",
        "release_id": release_id,
        "artist_id": artist_id,
        "message": f"Артист, на которого вы подписаны, выпустил релиз «{title}»",
    }
    delivered = 0
    for user_id in user_ids:
        delivered += await connections.send(user_id, notification)
    logger.info("[RabbitMQ -> WebSocket] release_id=%s subscribers=%s active_connections=%s",
                release_id, len(user_ids), delivered)
    return delivered


async def consume_events() -> None:
    import aio_pika

    while True:
        try:
            connection = await aio_pika.connect_robust(rabbitmq_url(), timeout=5)
            async with connection:
                channel = await connection.channel()
                await channel.set_qos(prefetch_count=10)
                queue = await channel.declare_queue(QUEUE, durable=True)
                logger.info("[RabbitMQ] waiting for events in queue=%s", QUEUE)
                async with queue.iterator() as stream:
                    consumer_ready.set()
                    async for message in stream:
                        try:
                            event = json.loads(message.body)
                            if not isinstance(event, dict):
                                raise ValueError("Event must be JSON object")
                            if event.get("event") == "new_release":
                                if not isinstance(event.get("title"), str):
                                    raise ValueError("title must be a string")
                                if not isinstance(event.get("release_id"), int) or not isinstance(event.get("artist_id"), int):
                                    raise ValueError("ID fields must be integers")
                        except (ValueError, UnicodeError, TypeError):
                            logger.exception("[RabbitMQ] invalid event discarded")
                            await message.reject(requeue=False)
                            continue
                        try:
                            await process_event(event)
                        except asyncio.CancelledError:
                            await message.reject(requeue=True)
                            raise
                        except Exception:
                            logger.exception("[RabbitMQ] handler failure; returning message to queue")
                            await message.reject(requeue=True)
                            await asyncio.sleep(2)
                        else:
                            await message.ack()
                consumer_ready.clear()
        except asyncio.CancelledError:
            consumer_ready.clear()
            raise
        except Exception:
            consumer_ready.clear()
            logger.exception("[RabbitMQ] connection failed; retry in 3 seconds")
            await asyncio.sleep(3)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(consume_events())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(title="BandWave Notification Service", lifespan=lifespan)


@app.get("/health")
async def health():
    if not consumer_ready.is_set():
        raise HTTPException(503, "RabbitMQ consumer is not ready")
    return {"status": "ok", "service": "notifications"}


@app.websocket("/ws")
async def websocket_notifications(websocket: WebSocket):
    token = websocket.query_params.get("token")
    user_id = await asyncio.to_thread(authenticated_user_id, token) if token else None
    if user_id is None:
        await websocket.close(code=1008, reason="Invalid or expired user token")
        return
    await connections.add(user_id, websocket)
    logger.info("[WebSocket] connected user_id=%s", user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        connections.remove(user_id, websocket)
        logger.info("[WebSocket] disconnected user_id=%s", user_id)
