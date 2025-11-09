from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

from .config import get_settings

settings = get_settings()


def main_menu_keyboard() -> InlineKeyboardMarkup:
    web_app = WebAppInfo(url=f"{settings.webapp_origin}/webapp")
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Открыть Амбар", web_app=web_app)]]
    )
