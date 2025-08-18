import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.openai_client import ask_gpt

async def random_fact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /random command
    """
    # Buttons
    keyboard = [
        [InlineKeyboardButton("Хочу ще факт 🔄", callback_data="fact_more")],
        [InlineKeyboardButton("Закінчити ❌", callback_data="fact_end")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Send image if exists
    image_path = os.path.join("images", "fact.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(photo=photo)

    # Get first fact
    fact = await ask_gpt("Розкажи цікавий науковий факт простою мовою.")
    await update.message.reply_text(f"🤔 Цікавий факт:\n\n{fact}", reply_markup=reply_markup)


async def random_fact_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles button clicks for /random
    """
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("Хочу ще факт 🔄", callback_data="fact_more")],
        [InlineKeyboardButton("Закінчити ❌", callback_data="fact_end")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if query.data == "fact_more":
        # Get new fact
        fact = await ask_gpt("Розкажи ще один цікавий науковий факт простою мовою.")
        # Send new fact as a separate message
        await query.message.reply_text(f"🤔 Цікавий факт:\n\n{fact}", reply_markup=reply_markup)

    elif query.data == "fact_end":
        # Edit last message to indicate end
        await query.message.edit_text("✅ Завершили! Використай /start щоб почати заново.")
