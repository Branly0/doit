from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.notifications import router as notifications_router
from app.api.todos import router as todos_router
from app.api.users import router as users_router
from app.core.config import get_settings
from app.db.session import engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title=get_settings().app_name, lifespan=lifespan)
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(todos_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
