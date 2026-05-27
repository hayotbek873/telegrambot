import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import TELEGRAM_TOKEN
from database.db import init_db
from handlers import start, mustaqil, referat, rasm, prezentatsiya, test, savol, subscription
from middlewares.subscription import SubscriptionMiddleware

logging.basicConfig(level=logging.INFO)


async def main():
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_TOKEN not set in .env file")

    bot = Bot(token=TELEGRAM_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    await bot.delete_webhook(drop_pending_updates=True)

    await init_db()

    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())

    dp.include_router(start.router)
    dp.include_router(mustaqil.router)
    dp.include_router(referat.router)
    dp.include_router(rasm.router)
    dp.include_router(prezentatsiya.router)
    dp.include_router(test.router)
    dp.include_router(savol.router)
    dp.include_router(subscription.router)

    logging.info("EduBot started!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
