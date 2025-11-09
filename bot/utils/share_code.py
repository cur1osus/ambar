from __future__ import annotations

import base64
import hashlib
import secrets
import time


def generate_share_code(area_id: int, user_id: int, length: int = 9) -> str:
    """Return a short uppercase code derived from area/user identifiers plus random entropy."""
    timestamp = int(time.time())
    entropy = f"{area_id}:{user_id}:{timestamp}:{secrets.token_hex(8)}".encode("utf-8")
    digest = hashlib.sha256(entropy).digest()
    encoded = base64.urlsafe_b64encode(digest[:length]).decode("utf-8")
    return encoded.rstrip("=").upper()
