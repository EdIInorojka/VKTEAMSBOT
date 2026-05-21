from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


UserRole = Literal["user", "support"]


class BotUserProfile(BaseModel):
    user_id: str = Field(..., examples=["u123"])
    full_name: str | None = Field(default=None, examples=["Иван Иванов"])
    email: str | None = Field(default=None, examples=["ivan@example.com"])
    role: UserRole | None = Field(default=None, examples=["user"])


class BotIncomingMessage(BaseModel):
    user: BotUserProfile
    chat_id: str | None = Field(default=None, examples=["ivan@example.com"])
    text: str = Field(default="", examples=["/menu"])
    command: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    send_to_luk_team: bool = Field(
        default=False,
        description="Если true, API попробует отправить ответ в LUK Team через Bot Adapter.",
    )


class BotMenuItem(BaseModel):
    title: str
    command: str


class BotResponse(BaseModel):
    text: str
    menu: list[BotMenuItem] = Field(default_factory=list)
    role: UserRole
    handled: bool = True


class SendTextRequest(BaseModel):
    chat_id: str = Field(..., examples=["ivan@example.com"])
    text: str = Field(..., examples=["Привет!"])


class SendTextResponse(BaseModel):
    ok: bool
    dry_run: bool = False
    status_code: int | None = None
    response: dict[str, Any] | str | None = None
    error: str | None = None
