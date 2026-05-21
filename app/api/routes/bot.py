from fastapi import APIRouter

from app.bot.dialog_router import DialogRouterService
from app.bot.schemas import BotIncomingMessage, BotResponse, SendTextRequest, SendTextResponse, UserRole
from app.core.config import get_settings
from app.integrations.luk_team_bot_adapter import LukTeamBotAdapter

router = APIRouter(prefix="/api/bot", tags=["bot"])

dialog_router = DialogRouterService()
bot_adapter = LukTeamBotAdapter(get_settings())


@router.post("/message", response_model=BotResponse)
def handle_bot_message(message: BotIncomingMessage) -> BotResponse:
    response = dialog_router.handle(message)

    if message.send_to_luk_team:
        chat_id = message.chat_id or message.user.email or message.user.user_id
        bot_adapter.send_text(chat_id=chat_id, text=response.text)

    return response


@router.get("/menu", response_model=BotResponse)
def get_menu(role: UserRole = "user") -> BotResponse:
    return BotResponse(
        text="Выберите действие:",
        menu=dialog_router.get_menu(role),
        role=role,
    )


@router.post("/send", response_model=SendTextResponse)
def send_text(request: SendTextRequest) -> SendTextResponse:
    return bot_adapter.send_text(chat_id=request.chat_id, text=request.text)
