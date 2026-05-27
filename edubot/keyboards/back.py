from aiogram.utils.keyboard import InlineKeyboardBuilder


def back_button(callback_data: str = "main_menu"):
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Ortga", callback_data=callback_data)
    return builder.as_markup()
