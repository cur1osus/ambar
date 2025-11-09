from __future__ import annotations

from typing import Iterable, Optional

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Area, AreaMember, User
from ..schemas import AreaCreate


async def get_or_create_user(
    session: AsyncSession, telegram_id: int, username: Optional[str]
) -> User:
    stmt: Select[tuple[User]] = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if user:
        return user

    user = User(telegram_id=telegram_id, username=username)
    session.add(user)
    await session.flush()
    return user


async def create_area(
    session: AsyncSession, owner: User, payload: AreaCreate
) -> Area:
    area = Area(name=payload.name, description=payload.description, owner=owner)
    session.add(area)
    await session.flush()

    member = AreaMember(area=area, user=owner, role="owner")
    session.add(member)
    await session.flush()
    return area


async def list_areas_for_user(session: AsyncSession, user_id: int) -> Iterable[Area]:
    stmt = (
        select(Area)
        .join(AreaMember, AreaMember.area_id == Area.id)
        .where(AreaMember.user_id == user_id)
        .order_by(Area.created_at.desc())
    )
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_area(session: AsyncSession, area_id: int) -> Optional[Area]:
    stmt = select(Area).where(Area.id == area_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def is_member(session: AsyncSession, area_id: int, user_id: int) -> bool:
    stmt = select(AreaMember).where(
        AreaMember.area_id == area_id, AreaMember.user_id == user_id
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


async def add_member(session: AsyncSession, area_id: int, user: User, role: str = "editor") -> None:
    membership = AreaMember(area_id=area_id, user=user, role=role)
    session.add(membership)
    await session.flush()
