from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Амбар"
    database_url: str = "mysql+aiomysql://ambar:ambar@localhost:3306/ambar"
    bot_token: str = ""
    media_root: Path = Path("media")
    webapp_origin: str = "http://localhost:8000"
    allowed_origins: List[str] = ["http://localhost:8000", "https://web.telegram.org"]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.webapp_origin not in settings.allowed_origins:
        settings.allowed_origins.append(settings.webapp_origin)
    settings.media_root.mkdir(parents=True, exist_ok=True)
    return settings
