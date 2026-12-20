import logging
import uuid
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from app.api.routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app = FastAPI(title="BandWave - лабораторная работа №5", version="5.0.0")

STATIC_DIRECTORY = Path(__file__).resolve().parents[2] / "static"
STATIC_DIRECTORY.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIRECTORY), name="static")


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


app.include_router(router)


@app.get("/health", tags=["Система"])
def health():
    return {"status": "ok"}
