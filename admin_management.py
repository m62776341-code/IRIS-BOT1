from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from storage import load, save


class UserCacheMiddleware(BaseMiddleware):
    """
    Telegram Bot API не позволяет узнать user_id по @username напрямую.
    Поэтому мы запоминаем username -> user_id каждого, кто написал в чат,
    где присутствует бот. Это позволяет команды вида "Мут ... @username"
    работать даже без реплая, если человек уже писал в чате раньше.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.from_user and event.from_user.username:
            storage_data = load()
            username_lower = event.from_user.username.lower()
            if storage_data["user_cache"].get(username_lower) != event.from_user.id:
                storage_data["user_cache"][username_lower] = event.from_user.id
                save(storage_data)

        return await handler(event, data)
