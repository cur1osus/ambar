from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import HTMLResponse

from bot.config import get_settings
from bot.db.models import Base  # noqa
from routes import areas, items, shares

settings = get_settings()
app = FastAPI(title=settings.app_name)

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR = BASE_DIR / "static"
INDEX_TEMPLATE_PATH = BASE_DIR / "templates" / "index.html"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(areas.router)
app.include_router(items.router)
app.include_router(shares.router)


def load_clicker_markup() -> str:
    """Read the clicker template from disk."""
    return INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    return HTMLResponse(load_clicker_markup())


@app.get("/health", tags=["health"])
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


MEDIA_DIR = settings.media_root
if MEDIA_DIR.exists():
    app.mount("/media", StaticFiles(directory=MEDIA_DIR, html=False), name="media")
