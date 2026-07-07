import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from app.bot.handlers import router
from app.core.config import settings
from app.db.database import init_db, SessionLocal
from app.services.seed import seed_demo_data


async def main():
    logging.basicConfig(level=logging.INFO)
    if not settings.bot_token or settings.bot_token == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError("BOT_TOKEN is missing. Put your token in .env")

    init_db()
    with SessionLocal() as db:
        seed_demo_data(db)

    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)

    logging.info("SmartDesk AI bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
