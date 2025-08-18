import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputFile
from telegram.ext import ContextTypes
from utils.openai_client import ask_gpt


async def random_fact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обробка команди /random
    """
    # Кнопки
    keyboard = [
        [InlineKeyboardButton("Хочу ще факт 🔄", callback_data="more_fact")],
        [InlineKeyboardButton("Закінчити ❌", callback_data="end")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Відправка картинки
    image_path = os.path.join("images", "fact.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(photo=InputFile(photo))

    # Отримуємо випадковий факт з ChatGPT
    fact = ask_gpt("Розкажи цікавий науковий факт простою мовою.")

    # Відповідь користувачу
    await update.message.reply_text(f"🤔 Цікавий факт:\n\n{fact}", reply_markup=reply_markup)


async def random_fact_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обробка натискань на кнопки для /random
    """
    query = update.callback_query
    await query.answer()

    if query.data == "more_fact":
        # Викликаємо знову random_fact
        fake_update = Update(update.update_id, message=query.message)
        await random_fact(fake_update, context)
    elif query.data == "end":
        await query.edit_message_text("✅ Завершили! Використай /start щоб почати заново.")
