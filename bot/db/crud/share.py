from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import ShareCode


async def create_share_code(
    session: AsyncSession,
    area_id: int,
    code: str,
    ttl_hours: int = 24,
) -> ShareCode:
    expires_at = datetime.utcnow() + timedelta(hours=ttl_hours)
    share_code = ShareCode(code=code, area_id=area_id, expires_at=expires_at, is_active=True)
    session.add(share_code)
    await session.flush()
    return share_code


async def get_active_code(session: AsyncSession, code: str) -> Optional[ShareCode]:
    stmt: Select[tuple[ShareCode]] = select(ShareCode).where(ShareCode.code == code)
    result = await session.execute(stmt)
    share_code = result.scalar_one_or_none()
    if not share_code:
        return None
    if not share_code.is_active:
        return None
    if share_code.expires_at and share_code.expires_at < datetime.utcnow():
        share_code.is_active = False
        await session.flush()
        return None
    return share_code


async def deactivate_code(session: AsyncSession, share_code: ShareCode) -> None:
    share_code.is_active = False
    await session.flush()
