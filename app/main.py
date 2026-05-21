from fastapi import FastAPI

from app.api.routes.bot import router as bot_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Bot-only API stub for LUK Team / VK Teams integration. No database yet.",
)

app.include_router(bot_router)


@app.get("/health", tags=["health"])
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "luk_team_dry_run": settings.luk_team_dry_run,
    }
