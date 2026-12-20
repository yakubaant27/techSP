import asyncio
import json
import logging
import os
from uuid import uuid4

QUEUE = "bandwave.new_releases"
logger = logging.getLogger("bandwave.events")


def rabbitmq_url() -> str:
    return os.getenv("RABBITMQ_URL", "amqp://guest:guest@127.0.0.1:5672/")


async def publish_new_release(*, release_id: int, artist_id: int, title: str) -> None:
    import aio_pika

    event = {
        "event": "new_release",
        "event_id": str(uuid4()),
        "release_id": release_id,
        "artist_id": artist_id,
        "title": title,
    }
    for attempt in range(1, 4):
        try:
            connection = await aio_pika.connect(rabbitmq_url(), timeout=5)
            async with connection:
                channel = await connection.channel(publisher_confirms=True)
                await channel.declare_queue(QUEUE, durable=True)
                await channel.default_exchange.publish(
                    aio_pika.Message(
                        body=json.dumps(event, ensure_ascii=False).encode("utf-8"),
                        content_type="application/json",
                        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                        message_id=event["event_id"],
                    ),
                    routing_key=QUEUE,
                    mandatory=True,
                )
            logger.info("[API -> RabbitMQ] new_release release_id=%s event_id=%s", release_id, event["event_id"])
            return
        except Exception:
            logger.exception("[API -> RabbitMQ] publication attempt %s/3 failed", attempt)
            if attempt < 3:
                await asyncio.sleep(attempt)
    logger.error("[API -> RabbitMQ] event_id=%s not delivered; release remains saved", event["event_id"])
