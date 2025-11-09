from __future__ import annotations

from dataclasses import dataclass

from fastapi import Header, HTTPException, status


@dataclass(slots=True)
class TelegramIdentity:
    telegram_id: int
    username: str | None


async def telegram_identity(
    x_telegram_id: int = Header(..., alias="X-Telegram-Id"),
    x_telegram_username: str | None = Header(None, alias="X-Telegram-Username"),
) -> TelegramIdentity:
    if not x_telegram_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="missing telegram id"
        )
    return TelegramIdentity(
        telegram_id=int(x_telegram_id), username=x_telegram_username
    )
