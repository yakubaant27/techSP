import argparse
import asyncio
import json
from getpass import getpass
from urllib.parse import urlencode

import httpx
from websockets.asyncio.client import connect


async def listen(login: str, password: str, api_url: str, ws_url: str) -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(f"{api_url.rstrip('/')}/auth/login", json={"login": login, "password": password})
        response.raise_for_status()
        token = response.json()["access_token"]
    uri = ws_url + ("&" if "?" in ws_url else "?") + urlencode({"token": token})
    print("Подключение к сервису уведомлений...")
    async with connect(uri) as websocket:
        print(f"Подключено. Ожидаем уведомления для {login} (Ctrl+C для выхода).")
        async for message in websocket:
            event = json.loads(message)
            print(f"[НОВОЕ УВЕДОМЛЕНИЕ] {event.get('message', event)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="BandWave: подписчик на WebSocket уведомления")
    parser.add_argument("--login", required=True, help="username или email слушателя")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    parser.add_argument("--ws-url", default="ws://127.0.0.1:8001/ws")
    args = parser.parse_args()
    try:
        asyncio.run(listen(args.login, getpass("Пароль: "), args.api_url, args.ws_url))
    except (KeyboardInterrupt, OSError, httpx.HTTPError) as exc:
        print(f"Соединение завершено: {exc}")


if __name__ == "__main__":
    main()
