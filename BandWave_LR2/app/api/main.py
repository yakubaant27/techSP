from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="BandWave - лабораторная работа №2", version="2.0.0")
app.include_router(router)

@app.get("/health", tags=["Система"])
def health():
    return {"status": "ok"}
