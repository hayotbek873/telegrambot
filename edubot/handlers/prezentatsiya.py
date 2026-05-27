import json
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import increment_usage, is_subscribed
from services.claude_service import claude_response
from services.pptx_service import create_presentation
from keyboards.back import back_button
from keyboards.main_menu import main_menu_keyboard

router = Router()


class PrezentatsiyaStates(StatesGroup):
    mavzu = State()
    slide_soni = State()
    uslub = State()


@router.callback_query(F.data == "prezentatsiya")
async def prezentatsiya_start(callback: types.CallbackQuery, state: FSMContext):
    subscribed = await is_subscribed(callback.from_user.id)
    if not subscribed:
        await callback.message.edit_text(
            "❌ Prezentatsiya yaratish faqat premium obuna uchun mavjud.\n\n"
            "Obuna bo'lish uchun 💎 Obuna bo'limiga o'ting.",
            reply_markup=main_menu_keyboard(),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "📊 <b>Prezentatsiya yaratish</b>\n\n"
        "Prezentatsiya mavzusini kiriting:",
        reply_markup=back_button(),
    )
    await state.set_state(PrezentatsiyaStates.mavzu)
    await callback.answer()


@router.message(PrezentatsiyaStates.mavzu)
async def prezentatsiya_mavzu(message: types.Message, state: FSMContext):
    await state.update_data(mavzu=message.text)
    await message.answer(
        "Slaydlar sonini tanlang:\n\n5 | 10 | 15",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(PrezentatsiyaStates.slide_soni)


@router.message(PrezentatsiyaStates.slide_soni)
async def prezentatsiya_slides(message: types.Message, state: FSMContext):
    if message.text not in ["5", "10", "15"]:
        await message.answer("Iltimos, 5, 10 yoki 15 sonlaridan birini kiriting:")
        return
    await state.update_data(slide_soni=int(message.text))
    await message.answer(
        "Uslubni tanlang:\n\n"
        "rasmiy - klassik ko'rinish\n"
        "zamonaviy - yorqin va zamonaviy\n"
        "oddiy - sodda va minimal",
        reply_markup=back_button("main_menu"),
    )
    await state.set_state(PrezentatsiyaStates.uslub)


@router.message(PrezentatsiyaStates.uslub)
async def prezentatsiya_style(message: types.Message, state: FSMContext):
    if message.text.lower() not in ["rasmiy", "zamonaviy", "oddiy"]:
        await message.answer("Iltimos, rasmiy, zamonaviy yoki oddiy uslublaridan birini tanlang:")
        return
    await state.update_data(uslub=message.text.lower())
    data = await state.get_data()
    await state.clear()

    processing = await message.answer("⏳ Prezentatsiya yaratilmoqda, biroz kuting...")

    try:
        system_prompt = (
            "Sen prezentatsiya uchun slayd kontentlarini tayyorlovchi asistansan. "
            "O'zbek tilida yoz. Faqat JSON formatda javob qaytar."
        )
        user_prompt = (
            f"Mavzu: {data['mavzu']}\n"
            f"Slaydlar soni: {data['slide_soni']}\n"
            f"Uslub: {data['uslub']}\n\n"
            "Quyidagi JSON strukturasida slayd kontentini tayyorla:\n"
            "{\n"
            '  "slides": [\n'
            '    {\n'
            '      "title": "Slayd sarlavhasi",\n'
            '      "content": ["punkt1", "punkt2", "punkt3"],\n'
            '      "notes": ""\n'
            "    }\n"
            "  ]\n"
            "}\n\n"
            f"{data['slide_soni']} ta slayd tayyorla. Faqat JSON qaytar."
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
        slides = content.get("slides", [])

        file_path = create_presentation(
            topic=data["mavzu"],
            slides_data=slides,
            style=data["uslub"],
        )

        await increment_usage(message.from_user.id, "prezentatsiya")

        await processing.delete()
        await message.answer_document(
            types.FSInputFile(file_path),
            caption=f"✅ Prezentatsiya tayyor!\n\nMavzu: {data['mavzu']}\nSlaydlar: {data['slide_soni']} ta",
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
