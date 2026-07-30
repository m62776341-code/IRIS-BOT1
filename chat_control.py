from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from config import OWNER_ID

router = Router()

OWNER_COMMANDS_TEXT = (
    "Здравствуйте, команды:\n\n"
    "newadmin - указать нового администратора\n"
    "banlist - лист банов\n\n"
    "Еще больше в разработке!"
)

NOT_OWNER_TEXT = "Ну по тебе не видно что ты владелец 🤷‍♂️"


@router.message(CommandStart(), F.chat.type == "private")
async def cmd_start(message: Message):
    if message.from_user.id == OWNER_ID:
        await message.answer(OWNER_COMMANDS_TEXT)
    else:
        await message.answer(NOT_OWNER_TEXT)
