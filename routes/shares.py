from __future__ import annotations

from fastapi import APIRouter, Depends

from bot.db.base import sessionmaker
from bot.db.schemas import ShareCodeRead
from bot.services.share_service import ShareService
from deps import TelegramIdentity, telegram_identity

router = APIRouter(prefix="/areas", tags=["shares"])
share_service = ShareService()


@router.post("/{area_id}/share", response_model=ShareCodeRead)
async def create_share_code(
    area_id: int,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        share_code = await share_service.create_share_code(
            session, area_id, identity.telegram_id, identity.username
        )
        return share_code
