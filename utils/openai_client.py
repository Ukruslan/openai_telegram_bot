import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Завантажуємо змінні середовища з .env
load_dotenv()

# Створюємо асинхронного клієнта
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


async def ask_gpt(prompt: str) -> str:

    # Викликає ChatGPT і повертає відповідь на заданий prompt.
    # Працює асинхронно.

    try:
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ Виникла помилка при зверненні до ChatGPT: {e}"
