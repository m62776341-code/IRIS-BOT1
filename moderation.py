from aiogram import F, Router
from aiogram.types import ChatPermissions, Message

from config import OWNER_ID
from storage import load
from utils.permissions import is_admin

router = Router()

LOCKED_PERMISSIONS = ChatPermissions(
    can_send_messages=False,
    can_send_audios=False,
    can_send_documents=False,
    can_send_photos=False,
    can_send_videos=False,
    can_send_video_notes=False,
    can_send_voice_notes=False,
    can_send_polls=False,
    can_send_other_messages=False,
    can_add_web_page_previews=False,
)

OPEN_PERMISSIONS = ChatPermissions(
    can_send_messages=True,
    can_send_audios=True,
    can_send_documents=True,
    can_send_photos=True,
    can_send_videos=True,
    can_send_video_notes=True,
    can_send_voice_notes=True,
    can_send_polls=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
)


@router.message(F.text == "-чат", F.chat.type.in_({"group", "supergroup"}))
async def close_chat(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return
    # Ограничения Telegram не касаются администраторов чата — им можно писать всегда
    await message.bot.set_chat_permissions(message.chat.id, LOCKED_PERMISSIONS)
    await message.answer("Чат закрыт.")


@router.message(F.text == "+чат", F.chat.type.in_({"group", "supergroup"}))
async def open_chat(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return
    await message.bot.set_chat_permissions(message.chat.id, OPEN_PERMISSIONS)
    await message.answer("Чат снова открыт для общения.")
