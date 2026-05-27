import json
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import increment_usage
from services.claude_service import claude_response
from services.docx_service import create_document
from keyboards.back import back_button

router = Router()


class MustaqilStates(StatesGroup):
    fan = State()
    mavzu = State()
    sahifa = State()


@router.callback_query(F.data == "mustaqil")
async def mustaqil_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📝 <b>Mustaqil ish yaratish</b>\n\n"
        "Fan nomini kiriting (masalan: O'zbek tili, Matematika):",
        reply_markup=back_button(),
    )
    await state.set_state(MustaqilStates.fan)
    await callback.answer()


@router.message(MustaqilStates.fan)
async def mustaqil_fan(message: types.Message, state: FSMContext):
    await state.update_data(fan=message.text)
    await message.answer(
        "Mavzuni kiriting (masalan: Fe'l turlari):",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(MustaqilStates.mavzu)


@router.message(MustaqilStates.mavzu)
async def mustaqil_mavzu(message: types.Message, state: FSMContext):
    await state.update_data(mavzu=message.text)
    await message.answer(
        "Sahifalar sonini tanlang:\n\n5 | 10 | 15",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(MustaqilStates.sahifa)


@router.message(MustaqilStates.sahifa)
async def mustaqil_sahifa(message: types.Message, state: FSMContext):
    if message.text not in ["5", "10", "15"]:
        await message.answer("Iltimos, 5, 10 yoki 15 sonlaridan birini kiriting:")
        return
    await state.update_data(sahifa=int(message.text))
    data = await state.get_data()
    await state.clear()

    processing = await message.answer("⏳ Mustaqil ish yaratilmoqda, biroz kuting...")

    try:
        system_prompt = (
            "Sen O'zbek tili va adabiyoti bo'yicha tajribali o'qituvchisan. "
            "Talaba uchun mustaqil ish yoz. Kirish, asosiy qism (3 bo'lim), "
            "xulosa va foydalanilgan adabiyotlar bo'lishi shart. O'zbek tilida yoz."
        )
        user_prompt = (
            f"Fan: {data['fan']}\n"
            f"Mavzu: {data['mavzu']}\n"
            f"Sahifalar soni: {data['sahifa']} sahifa\n\n"
            "Mustaqil ishni JSON formatda tayyorla. Quyidagi strukturada:\n"
            "{\n"
            '  "title": "Mavzu nomi",\n'
            '  "subject": "Fan nomi",\n'
            '  "sections": [\n'
            '    {"title": "Kirish", "content": "kirish matni"},'
            '    {"title": "1-bo\'lim", "content": "1-bo\'lim matni"},'
            '    {"title": "2-bo\'lim", "content": "2-bo\'lim matni"},'
            '    {"title": "3-bo\'lim", "content": "3-bo\'lim matni"}\n'
            "  ],\n"
            '  "conclusion": "xulosa matni",\n'
            '  "references": ["adabiyot1", "adabiyot2"]\n'
            "}\n\n"
            "Faqat JSON qaytar, boshqa matn yo'q."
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
        file_path = create_document(
            title=content.get("title", data["mavzu"]),
            subject=content.get("subject", data["fan"]),
            sections=content.get("sections", [{"title": "Kirish", "content": "Mazmun..."}]),
            conclusion=content.get("conclusion", "Xulosa..."),
            references=content.get("references", ["Adabiyotlar"]),
        )

        await increment_usage(message.from_user.id, "mustaqil_ish")

        await processing.delete()
        await message.answer_document(
            types.FSInputFile(file_path),
            caption=f"✅ Mustaqil ish tayyor!\n\nFan: {data['fan']}\nMavzu: {data['mavzu']}",
            reply_markup=back_button("main_menu"),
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
