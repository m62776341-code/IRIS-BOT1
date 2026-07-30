import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from config import OWNER_ID
from handlers.states import AdminStates, RoleStates
from storage import load, save
from utils.permissions import is_admin

router = Router()


def _is_owner(message: Message) -> bool:
    return message.from_user.id == OWNER_ID


@router.message(F.text.regexp(r"(?i)^newadmin$"))
async def cmd_newadmin(message: Message, state: FSMContext):
    if not _is_owner(message):
        return

    data = load()
    roles_text = "\n".join(data["roles"])
    await message.answer(
        "Укажите @username и напишите роль, например: @zipx09 - Владелец.\n\n"
        f"Доступные роли:\n{roles_text}\n\n"
        "Хотите добавить новую роль?\n"
        "Напишите plusrole и напишите название роли."
    )
    await state.set_state(AdminStates.waiting_username_role)


@router.message(AdminStates.waiting_username_role, F.text)
async def process_newadmin(message: Message, state: FSMContext):
    if not _is_owner(message):
        return

    # разрешаем в любой момент передумать и добавить роль вместо назначения
    if message.text.strip().lower() == "plusrole":
        await state.set_state(RoleStates.waiting_role_name)
        await message.answer("Напишите название новой роли.")
        return

    match = re.match(r"^@(\w+)\s*[-—:]\s*(.+)$", message.text.strip())
    if not match:
        await message.answer(
            "Не понял формат. Напишите так: @username - Роль\n"
            "Например: @zipx09 - Владелец"
        )
        return

    username, role_input = match.group(1), match.group(2).strip()
    data = load()
    role_found = next(
        (r for r in data["roles"] if r.lower() == role_input.lower()), None
    )
    if not role_found:
        await message.answer(
            "Такой роли нет в списке. Проверьте написание или добавьте её "
            "командой plusrole."
        )
        return

    user_id = data["user_cache"].get(username.lower())
    data["admins"][username.lower()] = {
        "username": username,
        "role": role_found,
        "user_id": user_id,
    }
    save(data)
    await state.clear()
    await message.answer(f"Готово! @{username} назначен(а) на роль «{role_found}».")


@router.message(F.text.regexp(r"(?i)^plusrole$"))
async def cmd_plusrole(message: Message, state: FSMContext):
    if not _is_owner(message):
        return
    await message.answer("Напишите название новой роли.")
    await state.set_state(RoleStates.waiting_role_name)


@router.message(RoleStates.waiting_role_name, F.text)
async def process_plusrole(message: Message, state: FSMContext):
    if not _is_owner(message):
        return

    role_name = message.text.strip()
    data = load()
    if any(r.lower() == role_name.lower() for r in data["roles"]):
        await message.answer("Такая роль уже есть.")
    else:
        data["roles"].append(role_name)
        save(data)
        await message.answer(f"Роль «{role_name}» добавлена.")
    await state.clear()


@router.message(F.text.regexp(r"(?i)^админ лист$"))
async def cmd_admin_list(message: Message):
    data = load()

    try:
        owner_chat = await message.bot.get_chat(OWNER_ID)
        owner_display = f"@{owner_chat.username}" if owner_chat.username else str(OWNER_ID)
    except Exception:
        owner_display = str(OWNER_ID)

    lines = ["Владелец", owner_display]

    for role in data["roles"]:
        if role.lower() == "владелец":
            continue
        role_admins = [
            a for a in data["admins"].values() if a["role"].lower() == role.lower()
        ]
        if not role_admins:
            continue
        lines.append("")
        lines.append(role)
        for admin in role_admins:
            lines.append(f"@{admin['username']}")

    await message.answer("\n".join(lines))


@router.message(F.text.regexp(r"(?i)^banlist$"))
async def cmd_banlist(message: Message):
    data = load()
    if not is_admin(data, message.from_user.id, message.from_user.username, OWNER_ID):
        return

    chat_id = str(message.chat.id)
    bans = data["bans"].get(chat_id, {})
    if not bans:
        await message.answer("Список банов пуст.")
        return

    lines = ["Список банов:"]
    for info in bans.values():
        lines.append(f"@{info['username']} — {info['reason']} (админ: @{info['by']})")
    await message.answer("\n".join(lines))
