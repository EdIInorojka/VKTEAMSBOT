from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8-sig")

    app_name: str = "LUK Team Bot Stub"
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    luk_team_api_url: str = "https://myteam.mail.ru/bot/v1"
    luk_team_bot_token: str = ""
    luk_team_dry_run: bool = True


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
