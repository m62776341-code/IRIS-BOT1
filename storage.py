import json
import os
import threading

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_FILE = os.path.join(DATA_DIR, "storage.json")

_lock = threading.Lock()

DEFAULT_ROLES = [
    "Владелец",
    "Главный администратор",
    "Старший администратор",
    "Совладелец",
    "Менеджер",
    "Разработчик",
    "Младший админ",
    "Администратор",
]

_DEFAULT_DATA = {
    "roles": list(DEFAULT_ROLES),
    "admins": {},       # username_lower -> {"username": str, "role": str, "user_id": int|None}
    "warns": {},        # str(chat_id) -> {user_key: count}
    "bans": {},         # str(chat_id) -> {str(user_id): {"username":..., "reason":..., "by":...}}
    "chat_locked": {},  # str(chat_id) -> bool
    "user_cache": {},   # username_lower -> user_id  (заполняется по мере сообщений в чате)
}


def _ensure_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(_DEFAULT_DATA, f, ensure_ascii=False, indent=2)


def load() -> dict:
    _ensure_file()
    with _lock:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

    changed = False
    for key, default_value in _DEFAULT_DATA.items():
        if key not in data:
            data[key] = list(default_value) if isinstance(default_value, list) else {}
            changed = True
    if changed:
        save(data)
    return data


def save(data: dict) -> None:
    with _lock:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
