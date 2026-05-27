from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import increment_usage
from services.claude_service import claude_response_with_history
from keyboards.back import back_button

router = Router()

SYSTEM_PROMPT = (
    "Sen O'zbekiston ta'lim tizimida o'qiyotgan talabalar uchun "
    "yordamchi sun'iy intellektsan. Savolga aniq, tushunarli, "
    "O'zbek tilida javob ber. Imkon qadar misollar keltir."
)


class SavolStates(StatesGroup):
    chat = State()


@router.callback_query(F.data == "savol")
async def savol_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "💬 <b>Savol-javob</b>\n\n"
        "O'qishingizga oid savolingizni yozing.\n"
        "Men sizga O'zbek tilida javob beraman.\n\n"
        "Chiqish uchun /cancel yozing.",
        reply_markup=back_button(),
    )
    await state.set_state(SavolStates.chat)
    await state.update_data(history=[])
    await callback.answer()


@router.message(SavolStates.chat)
async def savol_chat(message: types.Message, state: FSMContext):
    data = await state.get_data()
    history = data.get("history", [])

    user_msg = {"role": "user", "content": message.text}
    messages = history + [user_msg]

    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        response = await claude_response_with_history(
            SYSTEM_PROMPT, messages, max_tokens=2048
        )

        history = messages + [{"role": "assistant", "content": response}]
        if len(history) > 10:
            history = history[-10:]
        await state.update_data(history=history)

        await increment_usage(message.from_user.id, "savol_javob")

        if len(response) > 4096:
            for i in range(0, len(response), 4096):
                await message.answer(
                    response[i : i + 4096],
                    reply_markup=back_button("main_menu") if i + 4096 >= len(response) else None,
                )
        else:
            await message.answer(response, reply_markup=back_button("main_menu"))
    except Exception as e:
        await message.answer(
            "❌ Xatolik yuz berdi, qayta urinib ko'ring.",
            reply_markup=back_button("main_menu"),
        )


@router.message(F.text == "/cancel")
async def cancel_savol(message: types.Message, state: FSMContext):
    await state.clear()
    from handlers.start import start_command
    await start_command(message)
