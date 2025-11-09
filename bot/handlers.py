from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from .keyboards import main_menu_keyboard

router = Router()


@router.message(CommandStart())
async def command_start(message: Message) -> None:
    await message.answer(
        "👋 Добро пожаловать в Амбар!\n"
        "Создавай области хранения, добавляй предметы и делись доступом через WebApp.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("webapp"))
async def command_webapp(message: Message) -> None:
    await message.answer(
        "Открой WebApp, чтобы увидеть свои области:", reply_markup=main_menu_keyboard()
    )
