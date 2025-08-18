import os
from telegram import Update, InputFile
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters,
)
from utils.openai_client import ask_gpt

# Стан для ConversationHandler
ASKING = 1


async def gpt_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Початок діалогу з GPT (/gpt)
    """
    image_path = os.path.join("images", "gpt.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(photo=InputFile(photo))

    await update.message.reply_text("💡 Введи своє питання для ChatGPT:")
    return ASKING


async def gpt_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Отримання питання від користувача і передача в GPT
    """
    user_question = update.message.text
    answer = await ask_gpt(user_question)

    await update.message.reply_text(f"🤖 Відповідь ChatGPT:\n\n{answer}")
    return ConversationHandler.END


async def gpt_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Вихід з діалогу
    """
    await update.message.reply_text("❌ Сесію GPT завершено. Використай /start для нової команди.")
    return ConversationHandler.END


def get_gpt_handler():
    """
    Повертає ConversationHandler для GPT
    """
    return ConversationHandler(
        entry_points=[CommandHandler("gpt", gpt_start)],
        states={
            ASKING: [MessageHandler(filters.TEXT & ~filters.COMMAND, gpt_answer)]
        },
        fallbacks=[CommandHandler("cancel", gpt_cancel)],
    )
