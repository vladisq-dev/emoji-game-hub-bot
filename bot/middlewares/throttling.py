import time
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, TelegramObject


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate_limit: float = 1.1) -> None:
        self.rate_limit = rate_limit
        self.user_timestamps: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user is None:
            return await handler(event, data)

        now = time.monotonic()
        last_time = self.user_timestamps.get(user.id, 0.0)

        if now - last_time < self.rate_limit:
            if isinstance(event, CallbackQuery):
                await event.answer("⏳ Не кликай так часто!", show_alert=False)
            return None

        self.user_timestamps[user.id] = now

        # чистим старые записи чтобы не забивать память
        if len(self.user_timestamps) > 1000:
            cutoff = now - 60.0
            self.user_timestamps = {
                uid: ts for uid, ts in self.user_timestamps.items() if ts > cutoff
            }

        return await handler(event, data)
