from __future__ import annotations

from typing import Iterable, Optional

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Item
from ..schemas import ItemCreate, ItemUpdate


async def create_item(
    session: AsyncSession,
    area_id: int,
    payload: ItemCreate,
    image_path: Optional[str] = None,
) -> Item:
    item = Item(
        area_id=area_id,
        name=payload.name,
        storage_until=payload.storage_until,
        quantity=payload.quantity,
        notes=payload.notes,
        image_path=image_path,
    )
    session.add(item)
    await session.flush()
    return item


async def list_items(session: AsyncSession, area_id: int) -> Iterable[Item]:
    stmt: Select[tuple[Item]] = select(Item).where(Item.area_id == area_id).order_by(Item.created_at)
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_item(session: AsyncSession, item_id: int) -> Optional[Item]:
    stmt = select(Item).where(Item.id == item_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def update_item(
    session: AsyncSession, item: Item, payload: ItemUpdate, image_path: Optional[str] = None
) -> Item:
    if payload.name is not None:
        item.name = payload.name
    if payload.storage_until is not None:
        item.storage_until = payload.storage_until
    if payload.quantity is not None:
        item.quantity = payload.quantity
    if payload.notes is not None:
        item.notes = payload.notes
    if image_path is not None:
        item.image_path = image_path
    await session.flush()
    return item


async def adjust_quantity(session: AsyncSession, item: Item, delta: int) -> Item:
    item.quantity = max(0, item.quantity + delta)
    await session.flush()
    return item


async def delete_item(session: AsyncSession, item: Item) -> None:
    await session.delete(item)
