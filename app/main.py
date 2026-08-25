from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import instagram, telegram
from app.db.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Renova Modern AI Assistant", lifespan=lifespan)

app.include_router(instagram.router)
app.include_router(telegram.router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
