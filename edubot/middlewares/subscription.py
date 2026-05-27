from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from database.models import check_daily_limit, get_usage_remaining
from keyboards.main_menu import main_menu_keyboard


class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if isinstance(event, Message):
            user_id = event.from_user.id
            text = event.text or ""
            if text.startswith("/"):
                if text in ["/start", "/addpremium"]:
                    return await handler(event, data)
                allowed = await check_daily_limit(user_id)
                if not allowed:
                    remaining = await get_usage_remaining(user_id)
                    await event.answer(
                        "❗️ Kundalik limit tugadi.\n\n"
                        f"Bugun {remaining} ta so'rov qoldi.\n"
                        "Cheksiz foydalanish uchun obuna bo'ling! 💎",
                        reply_markup=main_menu_keyboard(),
                    )
                    return
            return await handler(event, data)

        if isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            cb_data = event.data
            skip_check = ["main_menu", "obuna", "profil", "subscription_info"]
            if cb_data in skip_check or cb_data.startswith("sub_"):
                return await handler(event, data)
            allowed = await check_daily_limit(user_id)
            if not allowed:
                remaining = await get_usage_remaining(user_id)
                await event.message.answer(
                    "❗️ Kundalik limit tugadi.\n\n"
                    f"Bugun {remaining} ta so'rov qoldi.\n"
                    "Cheksiz foydalanish uchun obuna bo'ling! 💎",
                    reply_markup=main_menu_keyboard(),
                )
                await event.answer()
                return
            return await handler(event, data)

        return await handler(event, data)
