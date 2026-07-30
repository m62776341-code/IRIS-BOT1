from aiogram import Router
from aiogram.filters import IS_MEMBER, IS_NOT_MEMBER, ChatMemberUpdatedFilter
from aiogram.types import ChatMemberUpdated

router = Router()

WELCOME_TEXT = "Спасибо, а теперь гони админку чтобы я работал"


@router.my_chat_member(
    ChatMemberUpdatedFilter(member_status_changed=IS_NOT_MEMBER >> IS_MEMBER)
)
async def on_bot_added(event: ChatMemberUpdated):
    await event.bot.send_message(event.chat.id, WELCOME_TEXT)
