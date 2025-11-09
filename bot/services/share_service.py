from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.crud import area as area_crud
from bot.db.crud import share as share_crud
from bot.db.models import Area
from bot.db.schemas import AreaCreate
from bot.utils.share_code import generate_share_code


class ShareService:
    async def _resolve_user(
        self, session: AsyncSession, telegram_id: int, username: str | None
    ):
        return await area_crud.get_or_create_user(session, telegram_id, username)

    async def create_area(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        payload: AreaCreate,
    ) -> Area:
        user = await self._resolve_user(session, telegram_id, username)
        area = await area_crud.create_area(session, user, payload)
        await session.commit()
        await session.refresh(area)
        return area

    async def create_share_code(
        self,
        session: AsyncSession,
        area_id: int,
        telegram_id: int,
        username: str | None,
    ):
        user = await self._resolve_user(session, telegram_id, username)
        area = await area_crud.get_area(session, area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="area not found"
            )
        if area.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="only owner can share"
            )

        code = generate_share_code(area_id, user.id)
        share_code = await share_crud.create_share_code(session, area_id, code)
        await session.commit()
        await session.refresh(share_code)
        return share_code

    async def join_by_code(
        self,
        session: AsyncSession,
        telegram_id: int,
        username: str | None,
        code: str,
    ) -> Area:
        share_code = await share_crud.get_active_code(session, code)
        if not share_code:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="code invalid or expired"
            )

        user = await self._resolve_user(session, telegram_id, username)
        if await area_crud.is_member(session, share_code.area_id, user.id):
            await session.commit()
            return await area_crud.get_area(session, share_code.area_id)

        await area_crud.add_member(session, share_code.area_id, user)
        await session.commit()
        area = await area_crud.get_area(session, share_code.area_id)
        return area

    async def list_areas(
        self, session: AsyncSession, telegram_id: int, username: str | None
    ):
        user = await self._resolve_user(session, telegram_id, username)
        return await area_crud.list_areas_for_user(session, user.id)
