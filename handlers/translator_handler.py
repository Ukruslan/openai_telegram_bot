from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from utils.openai_client import ask_gpt  # функція виклику ChatGPT

# Стан розмови
CHOOSING_LANGUAGE, TRANSLATING = range(2)

# Попередньо визначені мови перекладу
LANGUAGES = ["Українська", "Англійська", "Іспанська", "Німецька", "Французька"]

# Початок перекладача
async def translator_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "translator"
    keyboard = [[InlineKeyboardButton(lang, callback_data=lang)] for lang in LANGUAGES]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("Оберіть мову перекладу:", reply_markup=reply_markup)
    return CHOOSING_LANGUAGE


# Вибір мови
async def choose_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    language = query.data
    context.user_data["language"] = language
    await query.edit_message_text(
        f"✅ Мова обрана: {language}\nНадішліть текст для перекладу:"
    )

    return TRANSLATING


# Переклад тексту
async def translate_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    language = context.user_data.get("language", "Українська")

    prompt = f"Переклади наступний текст на {language}:\n{user_text}"
    translated_text = ask_gpt(prompt)  # якщо ask_gpt async → треба await ask_gpt(prompt)

    keyboard = [
        [InlineKeyboardButton("Змінити мову", callback_data="change")],
        [InlineKeyboardButton("Закінчити", callback_data="end")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(translated_text, reply_markup=reply_markup)
    return TRANSLATING


# Обробка кнопок після перекладу
async def translator_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "change":
        # малюємо клавіатуру вибору мов заново
        keyboard = [[InlineKeyboardButton(lang, callback_data=lang)] for lang in LANGUAGES]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text("Оберіть нову мову перекладу:", reply_markup=reply_markup)
        return CHOOSING_LANGUAGE

    elif data == "end":
        await query.edit_message_text("🔹 Перекладач завершено.")
        context.user_data.clear()
        return ConversationHandler.END


# ===== ConversationHandler для перекладача =====
def get_translator_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("translator", translator_start)],
        states={
            CHOOSING_LANGUAGE: [CallbackQueryHandler(choose_language)],
            TRANSLATING: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, translate_text),
                CallbackQueryHandler(translator_buttons),
            ],
        },
        fallbacks=[],
    )
