import re
from datetime import datetime

from aiogram import F, Router
from aiogram.types import ChatPermissions, Message

from config import OWNER_ID
from storage import load, save
from utils.duration import parse_duration
from utils.permissions import is_admin

router = Router()

NO_TARGET_MUTE = "И кого ты собираешься мутить?"
NO_TARGET_GENERIC = "И кого ты собираешься наказывать?"
USER_NOT_FOUND = (
    "Не могу найти этого пользователя по юзернейму. "
    "Ответьте на его сообщение или дождитесь, пока он что-то напишет в чате."
)


def _extract_username(text: str):
    match = re.search(r"@(\w+)", text)
    return match.group(1) if match else None


def _split_command(message: Message):
    """Возвращает (первая строка без команды, причина)."""
    lines = (message.text or "").split("\n", 1)
    first_line = lines[0].strip()
    reason = lines[1].strip() if len(lines) > 1 else "Не указана"
    return first_line, reason


async def _resolve_target(message: Message, rest: str):
    """Возвращает (user_id, отображаемое_имя) или (None, None/username)."""
    if message.reply_to_message and message.reply_to_message.from_user:
        target = message.reply_to_message.from_user
        return target.id, (target.username or target.first_name)

    username = _extract_username(rest)
    if not username:
        return None, None

    data = load()
    user_id = data["user_cache"].get(username.lower())
    return user_id, username


@router.message(
    F.text.regexp(r"(?i)^мут(\s|$)"), F.chat.type.in_({"group", "supergroup"})
)
async def cmd_mute(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return

    first_line, reason = _split_command(message)
    rest = first_line[3:].strip()  # убираем слово "Мут"

    username_in_line = _extract_username(rest)
    duration_text = rest
    if username_in_line:
        duration_text = rest.split("@" + username_in_line)[0].strip()

    user_id, username = await _resolve_target(message, rest)
    if not user_id and not username:
        await message.answer(NO_TARGET_MUTE)
        return
    if not user_id:
        await message.answer(USER_NOT_FOUND)
        return

    parsed = parse_duration(duration_text)
    if not parsed:
        await message.answer(
            "Не понял, на сколько мутить. Пример: Мут 40 минут @username"
        )
        return
    delta, human = parsed

    until = datetime.now() + delta
    await message.bot.restrict_chat_member(
        chat_id=message.chat.id,
        user_id=user_id,
        permissions=ChatPermissions(can_send_messages=False),
        until_date=until,
    )

    admin_username = message.from_user.username or message.from_user.first_name
    await message.answer(
        f"@{username} получил мут на {human}\n"
        f"Причина: {reason}\n"
        f"Замутил: @{admin_username}"
    )


@router.message(
    F.text.regexp(r"(?i)^варн(\s|$)"), F.chat.type.in_({"group", "supergroup"})
)
async def cmd_warn(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return

    first_line, _reason = _split_command(message)
    rest = first_line[4:].strip()  # убираем слово "Варн"

    user_id, username = await _resolve_target(message, rest)
    if not username:
        await message.answer(NO_TARGET_GENERIC)
        return

    chat_id = str(message.chat.id)
    data.setdefault("warns", {}).setdefault(chat_id, {})
    key = str(user_id) if user_id else username.lower()
    data["warns"][chat_id][key] = data["warns"][chat_id].get(key, 0) + 1
    save(data)

    admin_username = message.from_user.username or message.from_user.first_name
    await message.answer(f"@{username} получил варн\n" f"Админ: @{admin_username}")


@router.message(
    F.text.regexp(r"(?i)^бан(\s|$)"), F.chat.type.in_({"group", "supergroup"})
)
async def cmd_ban(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return

    first_line, reason = _split_command(message)
    rest = first_line[3:].strip()  # убираем слово "Бан"

    user_id, username = await _resolve_target(message, rest)
    if not username:
        await message.answer(NO_TARGET_GENERIC)
        return
    if not user_id:
        await message.answer(USER_NOT_FOUND)
        return

    await message.bot.ban_chat_member(chat_id=message.chat.id, user_id=user_id)

    admin_username = message.from_user.username or message.from_user.first_name
    chat_id = str(message.chat.id)
    data.setdefault("bans", {}).setdefault(chat_id, {})
    data["bans"][chat_id][str(user_id)] = {
        "username": username,
        "reason": reason,
        "by": admin_username,
    }
    save(data)

    await message.answer(
        f"@{username} получил бан\n"
        f"Причина: {reason}\n"
        f"Админ: @{admin_username}"
    )
