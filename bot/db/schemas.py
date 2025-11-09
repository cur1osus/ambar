from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    telegram_id: int
    username: Optional[str] = None


class UserRead(BaseModel):
    id: int
    telegram_id: int
    username: Optional[str]

    class Config:
        from_attributes = True


class AreaCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2048)


class AreaRead(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    storage_until: Optional[datetime] = None
    quantity: int = Field(1, ge=0)
    notes: Optional[str] = Field(None, max_length=2048)


class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    storage_until: Optional[datetime] = None
    quantity: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = Field(None, max_length=2048)


class ItemRead(BaseModel):
    id: int
    area_id: int
    name: str
    storage_until: Optional[datetime]
    quantity: int
    image_path: Optional[str]
    notes: Optional[str]

    class Config:
        from_attributes = True


class ShareCodeRead(BaseModel):
    code: str
    expires_at: Optional[datetime]

    class Config:
        from_attributes = True


class JoinAreaRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=64)
