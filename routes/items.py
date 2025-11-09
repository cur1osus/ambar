from __future__ import annotations

import json
from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile

from bot.db.base import sessionmaker
from bot.db.schemas import ItemCreate, ItemRead, ItemUpdate
from bot.services.item_service import ItemService
from deps import TelegramIdentity, telegram_identity

router = APIRouter(tags=["items"])
item_service = ItemService()


def _load_payload(raw: str, schema):
    data = json.loads(raw)
    return schema.model_validate(data)


@router.get("/areas/{area_id}/items", response_model=List[ItemRead])
async def list_items(
    area_id: int,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        items = await item_service.list_items(
            session, identity.telegram_id, identity.username, area_id
        )
        return items


@router.post("/areas/{area_id}/items", response_model=ItemRead, status_code=201)
async def create_item(
    area_id: int,
    payload: str = Form(..., description="ItemCreate payload as JSON"),
    upload: UploadFile | None = File(None),
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        item_payload = _load_payload(payload, ItemCreate)
        item = await item_service.create_item(
            session,
            telegram_id=identity.telegram_id,
            username=identity.username,
            area_id=area_id,
            payload=item_payload,
            upload=upload,
        )
        return item


@router.patch("/items/{item_id}", response_model=ItemRead)
async def update_item(
    item_id: int,
    payload: str = Form(...),
    upload: UploadFile | None = File(None),
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        item_payload = _load_payload(payload, ItemUpdate)
        item = await item_service.update_item(
            session,
            telegram_id=identity.telegram_id,
            username=identity.username,
            item_id=item_id,
            payload=item_payload,
            upload=upload,
        )
        return item


@router.post("/items/{item_id}/increment", response_model=ItemRead)
async def increment_item(
    item_id: int,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        return await item_service.adjust_quantity(
            session, identity.telegram_id, identity.username, item_id, delta=1
        )


@router.post("/items/{item_id}/decrement", response_model=ItemRead)
async def decrement_item(
    item_id: int,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        return await item_service.adjust_quantity(
            session, identity.telegram_id, identity.username, item_id, delta=-1
        )


@router.delete("/items/{item_id}", status_code=204)
async def delete_item(
    item_id: int,
    identity: TelegramIdentity = Depends(telegram_identity),
):
    async with sessionmaker() as session:
        await item_service.delete_item(
            session, identity.telegram_id, identity.username, item_id
        )
