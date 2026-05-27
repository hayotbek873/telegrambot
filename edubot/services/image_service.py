import aiohttp
import base64
import os
import tempfile
from config import GEMINI_API_KEY

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models"
    "/gemini-2.0-flash-exp-image-generation:generateContent"
)


async def generate_image(prompt: str) -> str:
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"gemini_rasm_{abs(hash(prompt))}.png")

    url = f"{GEMINI_URL}?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "temperature": 1,
        },
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=60)) as resp:
            if resp.status != 200:
                error_text = await resp.text()
                raise Exception(f"Gemini API xatosi ({resp.status}): {error_text}")

            data = await resp.json()

            candidates = data.get("candidates", [])
            if not candidates:
                raise Exception("Gemini javob bermadi")

            parts = candidates[0].get("content", {}).get("parts", [])
            for part in parts:
                if "inlineData" in part:
                    img_data = base64.b64decode(part["inlineData"]["data"])
                    with open(file_path, "wb") as f:
                        f.write(img_data)
                    return file_path

            raise Exception("Rasm topilmadi — Gemini faqat matn qaytardi")
