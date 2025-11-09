from __future__ import annotations

import secrets
from pathlib import Path
from typing import Optional

import aiofiles
from fastapi import UploadFile

from ..config import get_settings


class StorageService:
    def __init__(self, media_root: Optional[Path] = None) -> None:
        self._settings = get_settings()
        self.media_root = media_root or self._settings.media_root
        self.media_root.mkdir(parents=True, exist_ok=True)

    async def save_item_image(self, area_id: int, upload: UploadFile) -> str:
        suffix = Path(upload.filename or "upload.bin").suffix or ".jpg"
        token = secrets.token_hex(8)
        relative_path = Path(str(area_id)) / f"item_{token}{suffix}"
        absolute_path = self.media_root / relative_path
        absolute_path.parent.mkdir(parents=True, exist_ok=True)

        contents = await upload.read()
        async with aiofiles.open(absolute_path, "wb") as f:
            await f.write(contents)
        return str(relative_path).replace("\\", "/")
