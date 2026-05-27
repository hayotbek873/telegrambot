from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Mustaqil ish", callback_data="mustaqil")
    builder.button(text="📄 Referat", callback_data="referat")
    builder.button(text="🎨 Rasm yaratish", callback_data="rasm")
    builder.button(text="📊 Prezentatsiya", callback_data="prezentatsiya")
    builder.button(text="✅ Test materiallari", callback_data="test")
    builder.button(text="💬 Savol-javob", callback_data="savol")
    builder.button(text="👤 Profil", callback_data="profil")
    builder.button(text="💎 Obuna", callback_data="obuna")
    builder.adjust(2)
    return builder.as_markup()
