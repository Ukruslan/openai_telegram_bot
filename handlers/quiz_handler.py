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
CHOOSING_TOPIC, ASKING_QUESTION, ANSWERING = range(3)

# Попередньо визначені теми
TOPICS = ["Історія", "Наука", "Кіно", "Математика"]


async def quiz_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    image_path = os.path.join("images", "quiz.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(photo=InputFile(photo))

    keyboard = [[InlineKeyboardButton(t, callback_data=t)] for t in TOPICS]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("Оберіть тему для квізу:", reply_markup=reply_markup)
    context.user_data["score"] = 0
    context.user_data["question_number"] = 0
    return CHOOSING_TOPIC


async def choose_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    topic = query.data
    context.user_data["topic"] = topic
    await query.edit_message_text(f"✅ Тема обрана: {topic}\nОтримуємо перше питання...")

    return await ask_question(update, context)


async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    topic = context.user_data.get("topic")
    context.user_data["question_number"] += 1

    prompt = (
        f"Згенеруй одне запитання для квізу з теми '{topic}' "
        f"та правильну відповідь у форматі:\n"
        f"Питання: ...\nВідповідь: ..."
    )
    gpt_response = await ask_gpt(prompt)

    try:
        question_text, answer_text = gpt_response.split("Відповідь:")
        question_text = question_text.replace("Питання:", "").strip()
        answer_text = answer_text.strip()
    except Exception:
        question_text = gpt_response
        answer_text = "Невідома відповідь"

    context.user_data["current_answer"] = answer_text
    await update.effective_chat.send_message(f"❓ Питання {context.user_data['question_number']}: {question_text}")
    return ANSWERING


async def receive_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_answer = update.message.text.strip()
    correct_answer = context.user_data.get("current_answer", "")

    if user_answer.lower() == correct_answer.lower():
        context.user_data["score"] += 1
        response = f"✅ Правильно! Твій рахунок: {context.user_data['score']}"
    else:
        response = f"❌ Неправильно. Правильна відповідь: {correct_answer}\nТвій рахунок: {context.user_data['score']}"

    # Кнопки для наступного кроку
    keyboard = [
        [InlineKeyboardButton("Ще питання", callback_data="next")],
        [InlineKeyboardButton("Змінити тему", callback_data="change")],
        [InlineKeyboardButton("Закінчити", callback_data="end")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(response, reply_markup=reply_markup)
    return ASKING_QUESTION


async def quiz_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "next":
        await query.edit_message_text("Отримуємо наступне питання...")
        return await ask_question(update, context)
    elif data == "change":
        keyboard = [[InlineKeyboardButton(t, callback_data=t)] for t in TOPICS]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # оновлюємо повідомлення з вибором теми
        await query.edit_message_text("🔄 Оберіть нову тему:", reply_markup=reply_markup)

        # скидаємо прогрес
        context.user_data["topic"] = None
        context.user_data["question_number"] = 0
        return CHOOSING_TOPIC

    elif data == "end":
        await query.edit_message_text(
            f"🎉 Квіз завершено! Твій фінальний рахунок: {context.user_data.get('score',0)}"
        )
        context.user_data.clear()
        return ConversationHandler.END


def get_quiz_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("quiz", quiz_start)],
        states={
            CHOOSING_TOPIC: [CallbackQueryHandler(choose_topic)],
            ANSWERING: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_answer)],
            ASKING_QUESTION: [CallbackQueryHandler(quiz_buttons)],
        },
        fallbacks=[],
    )
