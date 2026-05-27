from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import increment_usage
from services.image_service import generate_image
from keyboards.back import back_button

router = Router()


class RasmStates(StatesGroup):
    prompt = State()


@router.callback_query(F.data == "rasm")
async def rasm_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🎨 <b>Rasm yaratish</b>\n\n"
        "Qanday rasm yaratishni xohlaysiz?\n"
        "O'zbek tilida tasvirlab bering:",
        reply_markup=back_button(),
    )
    await state.set_state(RasmStates.prompt)
    await callback.answer()


@router.message(RasmStates.prompt)
async def rasm_prompt(message: types.Message, state: FSMContext):
    prompt = message.text
    await state.clear()

    processing = await message.answer("⏳ Rasm yaratilmoqda, biroz kuting...")

    try:
        image_path = await generate_image(prompt)

        await increment_usage(message.from_user.id, "rasm")

        await processing.delete()
        await message.answer_photo(
            types.FSInputFile(image_path),
            caption="🎨 Sizning rasmingiz tayyor!",
            reply_markup=back_button("main_menu"),
        )
    except Exception as e:
        await processing.edit_text(
            "❌ Xatolik yuz berdi, qayta urinib ko'ring.",
            reply_markup=back_button("main_menu"),
        )
