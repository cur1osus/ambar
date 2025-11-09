from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends

from bot.db.base import sessionmaker
from bot.db.schemas import AreaCreate, AreaRead, JoinAreaRequest
from bot.services.share_service import ShareService
from deps import TelegramIdentity, telegram_identity

router = APIRouter(prefix="/areas", tags=["areas"])
share_service = ShareService()


@router.get("", response_model=List[AreaRead])
async def list_areas(
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        areas = await share_service.list_areas(
            session, identity.telegram_id, identity.username
        )
        return areas


@router.post("", response_model=AreaRead, status_code=201)
async def create_area(
    payload: AreaCreate,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        area = await share_service.create_area(
            session,
            telegram_id=identity.telegram_id,
            username=identity.username,
            payload=payload,
        )
        return area


@router.post("/join", response_model=AreaRead)
async def join_area(
    payload: JoinAreaRequest,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        area = await share_service.join_by_code(
            session,
            telegram_id=identity.telegram_id,
            username=identity.username,
            code=payload.code,
        )
        return area
