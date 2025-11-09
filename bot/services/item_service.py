from __future__ import annotations

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.crud import area as area_crud
from bot.db.crud import item as item_crud
from bot.db.schemas import ItemCreate, ItemUpdate

from .storage_service import StorageService


class ItemService:
    def __init__(self, storage: StorageService | None = None) -> None:
        self.storage = storage or StorageService()

    async def _resolve_user(
        self, session: AsyncSession, telegram_id: int, username: str | None
    ):
        user = await area_crud.get_or_create_user(session, telegram_id, username)
        return user.id

    async def _ensure_membership(
        self, session: AsyncSession, area_id: int, user_id: int
    ) -> None:
        if not await area_crud.is_member(session, area_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="access denied"
            )

    async def create_item(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        area_id: int,
        payload: ItemCreate,
        upload: UploadFile | None,
    ):
        area = await area_crud.get_area(session, area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="area not found"
            )
        user_id = await self._resolve_user(session, telegram_id, username)
        await self._ensure_membership(session, area_id, user_id)

        image_path = None
        if upload is not None:
            image_path = await self.storage.save_item_image(area_id, upload)
        item = await item_crud.create_item(
            session, area_id, payload, image_path=image_path
        )
        await session.commit()
        await session.refresh(item)
        return item

    async def list_items(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        area_id: int,
    ):
        user_id = await self._resolve_user(session, telegram_id, username)
        await self._ensure_membership(session, area_id, user_id)
        return await item_crud.list_items(session, area_id)

    async def update_item(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        item_id: int,
        payload: ItemUpdate,
        upload: UploadFile | None,
    ):
        item = await item_crud.get_item(session, item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="item not found"
            )
        user_id = await self._resolve_user(session, telegram_id, username)
        await self._ensure_membership(session, item.area_id, user_id)

        image_path = None
        if upload is not None:
            image_path = await self.storage.save_item_image(item.area_id, upload)
        updated = await item_crud.update_item(
            session, item, payload, image_path=image_path
        )
        await session.commit()
        await session.refresh(updated)
        return updated

    async def adjust_quantity(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        item_id: int,
        delta: int,
    ):
        item = await item_crud.get_item(session, item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="item not found"
            )
        user_id = await self._resolve_user(session, telegram_id, username)
        await self._ensure_membership(session, item.area_id, user_id)
        updated = await item_crud.adjust_quantity(session, item, delta)
        await session.commit()
        await session.refresh(updated)
        return updated

    async def delete_item(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        item_id: int,
    ) -> None:
        item = await item_crud.get_item(session, item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="item not found"
            )
        user_id = await self._resolve_user(session, telegram_id, username)
        await self._ensure_membership(session, item.area_id, user_id)
        await item_crud.delete_item(session, item)
        await session.commit()
