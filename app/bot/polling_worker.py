import json
import logging
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from app.bot.dialog_router import DialogRouterService
from app.bot.schemas import BotIncomingMessage, BotUserProfile
from app.core.config import get_settings
from app.integrations.luk_team_bot_adapter import LukTeamBotAdapter

logger = logging.getLogger(__name__)


class LukTeamPollingWorker:
    def __init__(self):
        self.settings = get_settings()
        self.dialog_router = DialogRouterService()
        self.bot_adapter = LukTeamBotAdapter(self.settings)
        self.last_event_id = 0

    def start(self):
        self._validate_settings()
        logger.info("LUK Team polling started api_url=%s", self.settings.luk_team_api_url)

        while True:
            try:
                events = self.get_events()

                for event in events:
                    self.process_event(event)

            except Exception:
                logger.exception("Polling error")

            time.sleep(2)

    def _validate_settings(self) -> None:
        if not self.settings.luk_team_bot_token:
            raise RuntimeError(
                "LUK_TEAM_BOT_TOKEN is empty. Add bot token to .env before starting polling."
            )

    def get_events(self) -> list[dict]:
        params = urlencode(
            {
                "token": self.settings.luk_team_bot_token,
                "lastEventId": self.last_event_id,
                "pollTime": 30,
            }
        )

        url = f"{self.settings.luk_team_api_url}/events/get?{params}"

        try:
            with urlopen(url, timeout=60) as response:
                raw = response.read().decode("utf-8")
                data = json.loads(raw)
        except HTTPError as error:
            raw = error.read().decode("utf-8", errors="replace")
            logger.error(
                "LUK Team events/get HTTP error status=%s response=%s",
                error.code,
                raw,
            )
            return []
        except URLError as error:
            logger.error("LUK Team events/get URL error: %s", error)
            return []
        except json.JSONDecodeError:
            logger.exception("LUK Team events/get returned invalid JSON")
            return []

        events = data.get("events", [])
        logger.info("LUK Team events received count=%s", len(events))

        if events:
            self.last_event_id = max(
                int(event.get("eventId", self.last_event_id))
                for event in events
            )

        return events

    def process_event(self, event: dict):
        logger.debug("LUK Team event: %s", json.dumps(event, ensure_ascii=False))

        if event.get("type") != "newMessage":
            return

        payload = event.get("payload", {})

        from_user = payload.get("from", {})
        chat = payload.get("chat", {})
        chat_id = chat.get("chatId") or payload.get("chatId")
        text = payload.get("text") or ""

        message = BotIncomingMessage(
            user=BotUserProfile(
                user_id=str(from_user.get("userId", "unknown")),
                full_name=from_user.get("firstName") or from_user.get("name"),
                email=from_user.get("email"),
            ),
            chat_id=str(chat_id) if chat_id else None,
            text=text,
            payload=payload,
        )

        logger.info(
            "Incoming message user=%s text=%s",
            message.user.user_id,
            message.text,
        )

        response = self.dialog_router.handle(message)

        chat_id = message.chat_id

        if not chat_id:
            logger.warning("No chat_id for reply")
            return

        send_result = self.bot_adapter.send_text(
            chat_id=chat_id,
            text=response.text,
        )
        if not send_result.ok:
            logger.error(
                "Reply send failed chat_id=%s error=%s response=%s",
                chat_id,
                send_result.error,
                send_result.response,
            )
        else:
            logger.info("Reply sent chat_id=%s dry_run=%s", chat_id, send_result.dry_run)
