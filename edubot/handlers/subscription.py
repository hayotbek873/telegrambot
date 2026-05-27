from datetime import datetime
from aiogram import Router, types, F
from aiogram.filters import Command
from database.models import get_or_create_user, get_usage_remaining, is_subscribed, add_subscription
from config import PREMIUM_PRICE, ADMIN_USERNAME
from keyboards.main_menu import main_menu_keyboard
from keyboards.back import back_button

router = Router()


@router.callback_query(F.data == "obuna")
async def obuna_info(callback: types.CallbackQuery):
    subscribed = await is_subscribed(callback.from_user.id)
    user = await get_or_create_user(callback.from_user.id)

    text = "💎 <b>Obuna tizimi</b>\n\n"

    if subscribed:
        expiry = user.get("subscription_expiry", "Noma'lum")
        text += (
            "✅ Siz premium obunaga egasiz!\n\n"
            f"Amal qilish muddati: {expiry}\n\n"
            "Barcha imkoniyatlardan cheksiz foydalanishingiz mumkin."
        )
    else:
        text += (
            "📋 <b>Bepul tarif:</b>\n"
            "• Kuniga 3 ta so'rov\n"
            "• Maksimal 5 sahifa\n"
            "• Prezentatsiya mavjud emas\n\n"
            "⭐️ <b>Premium (29,900 so'm/oy):</b>\n"
            "• Cheksiz so'rovlar\n"
            "• Barcha funksiyalar ochiq\n"
            "• 20 sahifagacha hujjatlar\n"
            "• 15 slaydgacha prezentatsiya\n\n"
            "💳 <b>To'lov qilish uchun:</b>\n"
            f"Card: 8600 XXXX XXXX XXXX\n"
            f"Summa: {PREMIUM_PRICE}\n"
            f"To'lovdan so'ng chekni @{ADMIN_USERNAME} ga yuboring"
        )

    await callback.message.edit_text(text, reply_markup=back_button("main_menu"))
    await callback.answer()


@router.callback_query(F.data == "profil")
async def profil(callback: types.CallbackQuery):
    user = await get_or_create_user(callback.from_user.id)
    remaining = await get_usage_remaining(callback.from_user.id)
    subscribed = await is_subscribed(callback.from_user.id)

    sub_status = "Faol" if subscribed else "Yo'q"
    text = (
        "<b>Profil</b>\n\n"
        f"ID: <code>{user['telegram_id']}</code>\n"
        f"Ism: {user.get('full_name', 'Noma\'lum')}\n"
        f"Username: @{user.get('username', 'yo\'q')}\n\n"
        f"⭐️ Obuna: {sub_status}\n"
    )

    if subscribed:
        expiry = user.get('subscription_expiry', "Noma'lum")
        text += f"📅 Muddat: {expiry}\n\n"
        text += "Cheksiz foydalanish imkoniyati"
    else:
        remaining_count = remaining if remaining >= 0 else 0
        text += f"Kunlik limit: {remaining_count} ta qoldi"

    from keyboards.back import back_button
    kb = back_button("main_menu")
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.message(Command("addpremium"))
async def add_premium(message: types.Message):
    if message.from_user.username != ADMIN_USERNAME:
        return

    args = message.text.split()
    if len(args) != 3:
        await message.answer("Noto'g'ri format. /addpremium {user_id} {days}")
        return

    try:
        user_id = int(args[1])
        days = int(args[2])
        await add_subscription(user_id, days)
        await message.answer(f"✅ Foydalanuvchi {user_id} ga {days} kun obuna qo'shildi!")
    except ValueError:
        await message.answer("Noto'g'ri format. /addpremium {user_id} {days}")
    except Exception as e:
        await message.answer(f"Xatolik: {str(e)}")
