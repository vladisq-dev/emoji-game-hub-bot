import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.config import load_config
from bot.database.db import Database
from bot.handlers.admin import router as admin_router
from bot.handlers.arcade import router as arcade_router
from bot.handlers.game import router as game_router
from bot.middlewares.throttling import ThrottlingMiddleware


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    config = load_config()
    db = Database("quiz_game.db")
    await db.init_db()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    throttling = ThrottlingMiddleware(rate_limit=1.1)
    dp.message.middleware(throttling)
    dp.callback_query.middleware(throttling)

    dp["db"] = db
    dp["admin_id"] = config.admin_id

    dp.include_router(admin_router)
    dp.include_router(arcade_router)
    dp.include_router(game_router)

    logging.info("Бот Emoji Game Hub запущен")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")
