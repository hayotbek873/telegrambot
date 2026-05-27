import json
import re
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import increment_usage
from services.claude_service import claude_response
from services.docx_service import create_test_document
from keyboards.back import back_button

router = Router()


class TestStates(StatesGroup):
    fan = State()
    mavzu = State()
    savol_soni = State()
    qiyinlik = State()


@router.callback_query(F.data == "test")
async def test_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "✅ <b>Test materiallari yaratish</b>\n\n"
        "Fan nomini kiriting:",
        reply_markup=back_button(),
    )
    await state.set_state(TestStates.fan)
    await callback.answer()


@router.message(TestStates.fan)
async def test_fan(message: types.Message, state: FSMContext):
    await state.update_data(fan=message.text)
    await message.answer(
        "Test mavzusini kiriting:",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(TestStates.mavzu)


@router.message(TestStates.mavzu)
async def test_mavzu(message: types.Message, state: FSMContext):
    await state.update_data(mavzu=message.text)
    await message.answer(
        "Savollar sonini tanlang:\n\n10 | 20 | 30",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(TestStates.savol_soni)


@router.message(TestStates.savol_soni)
async def test_count(message: types.Message, state: FSMContext):
    if message.text not in ["10", "20", "30"]:
        await message.answer("Iltimos, 10, 20 yoki 30 sonlaridan birini kiriting:")
        return
    await state.update_data(savol_soni=int(message.text))
    await message.answer(
        "Qiyinlik darajasini tanlang:\n\n"
        "oson - asosiy tushunchalar\n"
        "o'rta - o'rtacha daraja\n"
        "qiyin - murakkab savollar",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(TestStates.qiyinlik)


@router.message(TestStates.qiyinlik)
async def test_difficulty(message: types.Message, state: FSMContext):
    if message.text.lower() not in ["oson", "o'rta", "o‘rta", "qiyin"]:
        await message.answer("Iltimos, oson, o'rta yoki qiyin darajalaridan birini tanlang:")
        return
    difficulty = "o'rta" if message.text.lower() in ["o'rta", "o‘rta"] else message.text.lower()
    await state.update_data(qiyinlik=difficulty)
    data = await state.get_data()
    await state.clear()

    processing = await message.answer("⏳ Test materiallari yaratilmoqda, biroz kuting...")

    try:
        system_prompt = (
            "Sen O'zbekiston ta'lim tizimi uchun test savollari tuzuvchi ekspertsan. "
            "O'zbek tilida testlar tayyorla."
        )
        user_prompt = (
            f"Fan: {data['fan']}\n"
            f"Mavzu: {data['mavzu']}\n"
            f"Savollar soni: {data['savol_soni']}\n"
            f"Qiyinlik: {data['qiyinlik']}\n\n"
            "Har bir test 4 variantli (A, B, C, D) bo'lsin. "
            "Quyidagi JSON formatda tayyorla:\n"
            "{\n"
            '  "questions": [\n'
            "    {\n"
            '      "question": "Savol matni?",\n'
            '      "variants": ["A) variant", "B) variant", "C) variant", "D) variant"],\n'
            '      "answer": "A"\n'
            "    }\n"
            "  ]\n"
            "}\n\n"
            f"Faqat JSON qaytar, boshqa matn yo'q."
        )

        response_text = await claude_response(system_prompt, user_prompt, max_tokens=8192)
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()

        content = json.loads(response_text)
        questions = content.get("questions", [])

        with_answers_path = create_test_document(questions, include_answers=True)
        without_answers_path = create_test_document(questions, include_answers=False)

        await increment_usage(message.from_user.id, "test")

        text_message = "✅ <b>Test materiallari tayyor!</b>\n\n"
        for i, q in enumerate(questions[:5], 1):
            text_message += f"<b>{i}. {q['question']}</b>\n"
            for v in q.get("variants", []):
                text_message += f"{v}\n"
            text_message += f"<b>Javob: {q.get('answer', '?')}</b>\n\n"

        if len(questions) > 5:
            text_message += f"...va yana {len(questions) - 5} ta savol\n\n"

        await processing.delete()
        await message.answer(text_message)
        await message.answer_document(
            types.FSInputFile(with_answers_path),
            caption="📄 Javoblari bilan test",
            reply_markup=back_button("main_menu"),
        )
        await message.answer_document(
            types.FSInputFile(without_answers_path),
            caption="📄 Javoblarsiz test (o'quvchilar uchun)",
        )
    except json.JSONDecodeError:
        await processing.edit_text(
            "❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.",
            reply_markup=back_button("main_menu"),
        )
    except Exception as e:
        await processing.edit_text(
            "❌ Xatolik yuz berdi, qayta urinib ko'ring.",
            reply_markup=back_button("main_menu"),
        )
