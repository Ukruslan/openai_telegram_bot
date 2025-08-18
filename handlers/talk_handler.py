import os
from telegram import (
    Update, InputFile,
    InlineKeyboardButton, InlineKeyboardMarkup
)
from telegram.ext import (
    ContextTypes, ConversationHandler,
    CommandHandler, MessageHandler, CallbackQueryHandler, filters
)
from utils.openai_client import ask_gpt

# Стан розмови
CHOOSING, TALKING = range(2)

# Попередньо визначені особистості з промптами
PERSONALITIES = {
    "elon": "Ти – Ілон Маск. Відповідай як Ілон, з його стилем мислення і гумором.",
    "shevchenko": "Ти – Тарас Шевченко. Відповідай в стилі українського Кобзаря.",
    "einstein": "Ти – Альберт Ейнштейн. Відповідай як великий фізик, простою мовою.",
}


async def talk_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Початок команди /talk – вибір особистості
    """
    image_path = os.path.join("images", "talk.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(photo=InputFile(photo))

    keyboard = [
        [InlineKeyboardButton("Ілон Маск 🚀", callback_data="elon")],
        [InlineKeyboardButton("Тарас Шевченко 📖", callback_data="shevchenko")],
        [InlineKeyboardButton("Альберт Ейнштейн 🧠", callback_data="einstein")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("З ким хочеш поговорити? Обери:", reply_markup=reply_markup)
    return CHOOSING


async def choose_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Вибір особистості (callback)
    """
    query = update.callback_query
    await query.answer()

    choice = query.data
    context.user_data["personality"] = choice

    await query.edit_message_text(
        f"✅ Ти вибрав: {choice.title()}\n"
        "Тепер пиши свої повідомлення, а я відповідатиму від його імені.\n"
        "Натисни /end щоб закінчити."
    )
    return TALKING


async def talk_with_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Діалог з обраною особистістю
    """
    choice = context.user_data.get("personality")
    if not choice:
        await update.message.reply_text("⚠️ Спочатку вибери особистість через /talk")
        return ConversationHandler.END

    base_prompt = PERSONALITIES[choice]
    user_message = update.message.text

    response = await ask_gpt(f"{base_prompt}\nКористувач: {user_message}")
    await update.message.reply_text(f"{response}\n\n❌ Напиши /end щоб завершити.")
    return TALKING


async def talk_end(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Завершення діалогу
    """
    await update.message.reply_text("✅ Діалог завершено. Використай /start для нових команд.")
    context.user_data.clear()
    return ConversationHandler.END


def get_talk_handler():
    """
    ConversationHandler для /talk
    """
    return ConversationHandler(
        entry_points=[CommandHandler("talk", talk_start)],
        states={
            CHOOSING: [CallbackQueryHandler(choose_personality)],
            TALKING: [MessageHandler(filters.TEXT & ~filters.COMMAND, talk_with_personality)],
        },
        fallbacks=[CommandHandler("end", talk_end)],
    )
