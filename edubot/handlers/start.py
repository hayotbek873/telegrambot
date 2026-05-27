from aiogram import Router, types
from aiogram.filters import Command
from database.models import get_or_create_user
from keyboards.main_menu import main_menu_keyboard

router = Router()


@router.message(Command("start"))
async def start_command(message: types.Message):
    user = message.from_user
    await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        full_name=user.full_name,
    )

    welcome_text = (
        f"Assalomu alaykum, {user.full_name or 'foydalanuvchi'}! 👋\n\n"
        "EduBot — AI yordamida ta'lim materiallarini yaratuvchi bot.\n\n"
        "Quyidagilarni yaratishingiz mumkin:\n"
        "📝 Mustaqil ishlar\n"
        "📄 Referatlar\n"
        "🎨 Rasmlar\n"
        "📊 Prezentatsiyalar\n"
        "✅ Test materiallari\n\n"
        "Kerakli bo'limni tanlang:"
    )

    await message.answer(welcome_text, reply_markup=main_menu_keyboard())


@router.callback_query(lambda c: c.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Kerakli bo'limni tanlang:",
        reply_markup=main_menu_keyboard(),
    )
    await callback.answer()
