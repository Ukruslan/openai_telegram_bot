import logging
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
from handlers.random_handler import random_fact, random_fact_buttons
from handlers.gpt_handler import get_gpt_handler
from handlers.talk_handler import get_talk_handler
from handlers.quiz_handler import get_quiz_handler
from handlers.translator_handler import get_translator_handler

# Завантаження токенів
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Логування
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


# Хендлери
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = await update.effective_user

    # Шлях до картинки
    image_path = os.path.join("images", "welcome.jpg")
    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(
                photo=photo,
                caption=(
                    f"Привіт, {user.first_name}! 👋\n\n"
                    f"Я бот з ChatGPT. Використай:\n"
                    f"/random – випадковий факт\n"
                    f"/gpt – постав своє запитання\n"
                    f"/talk – діалог із відомою особистістю\n"
                    f"/quiz – спробуй пройти квіз\n"
                    f"/translator - введи текст для перекладу\n"
                )
            )
    else:
        await update.message.reply_text(
            f"Привіт, {user.first_name}! 👋\n"
            f"Я бот з ChatGPT. Використай:\n"
            f"/random – випадковий факт\n"
            f"/gpt – постав своє запитання\n"
            f"/talk – діалог із відомою особистістю\n"
            f"/quiz – спробуй пройти квіз\n"
            f"/translator - введи текст для перекладу\n"
        )



# Запуск бота
def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("❌ TELEGRAM_BOT_TOKEN не знайдено у .env файлі")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Команди
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("random", random_fact))
    app.add_handler(get_gpt_handler())
    app.add_handler(get_talk_handler())
    app.add_handler(get_quiz_handler())
    app.add_handler(get_translator_handler())

    # Кнопки з фільтром pattern для уникнення конфліктів
    app.add_handler(CallbackQueryHandler(random_fact_buttons, pattern="^fact_"))

    logger.info("Бот запущений...")
    app.run_polling()


if __name__ == "__main__":
    main()
