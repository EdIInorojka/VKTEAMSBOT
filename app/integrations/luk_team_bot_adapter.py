import json
import logging
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.bot.schemas import SendTextResponse
from app.core.config import Settings

logger = logging.getLogger(__name__)


class LukTeamBotAdapter:
    def __init__(self, settings: Settings):
        self.api_url = settings.luk_team_api_url.rstrip("/")
        self.token = settings.luk_team_bot_token
        self.dry_run = settings.luk_team_dry_run

    def send_text(self, chat_id: str, text: str) -> SendTextResponse:
        if self.dry_run or not self.token:
            logger.info("LUK Team dry-run send_text chat_id=%s text=%s", chat_id, text)
            return SendTextResponse(
                ok=True,
                dry_run=True,
                response={
                    "chat_id": chat_id,
                    "text": text,
                    "reason": "LUK_TEAM_DRY_RUN=true or token is empty",
                },
            )

        url = f"{self.api_url}/messages/sendText"
        body = urlencode(
            {
                "token": self.token,
                "chatId": chat_id,
                "text": text,
            }
        ).encode("utf-8")

        request = Request(
            url=url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        try:
            with urlopen(request, timeout=15) as response:
                raw = response.read().decode("utf-8")
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError:
                    parsed = raw

                return SendTextResponse(
                    ok=200 <= response.status < 300,
                    dry_run=False,
                    status_code=response.status,
                    response=parsed,
                )

        except HTTPError as error:
            raw = error.read().decode("utf-8", errors="replace")
            logger.exception("LUK Team HTTP error")
            return SendTextResponse(
                ok=False,
                dry_run=False,
                status_code=error.code,
                response=raw,
                error=str(error),
            )

        except URLError as error:
            logger.exception("LUK Team URL error")
            return SendTextResponse(
                ok=False,
                dry_run=False,
                error=str(error),
            )
