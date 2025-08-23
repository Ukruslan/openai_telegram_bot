# 🤖 Telegram ChatGPT Bot

This Telegram bot uses ChatGPT and provides several useful features:
- `/random` – get a random fact  
- `/gpt` – ask your own question to ChatGPT  
- `/talk` – have a dialogue with a famous personality  
- `/quiz` – take a fun quiz  
- `/translator` – translate any text  

## 🚀 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/telegram-gpt-bot.git
   cd telegram-gpt-bot
2. Create and activate a virtual environment: python -m venv venv source venv/bin/activate # for Linux/Mac venv\Scripts\activate # for Windows

3. Install dependencies: pip install -r requirements.txt

4. Create a .env file in the project root and add your bot token: TELEGRAM_BOT_TOKEN=your_bot_token_here

▶️ Run the bot python main.py

Logs will be saved in bot.log.

📂 Project structure project/ │── main.py # Entry point │── handlers/ # Handlers for different commands │ ├── random_handler.py │ ├── gpt_handler.py │ ├── talk_handler.py │ ├── quiz_handler.py │ └── translator_handler.py │── .env # Tokens and secrets (DO NOT commit!) │── requirements.txt # Dependencies │── bot.log # Bot logs └── README.md

Features
/start - Welcome message with main menu
Random fact generator with GPT integration
Direct GPT chat interface
Personality-based conversations (Ілон Маск, Тарас Шевченко, Альберт Ейнштейн)
Quiz functionality
Translator -  translator from other languages ("Ukrainian", "English", "Spanish", "German", "French")


Requirements
Python 3.7+
Telegram Bot Token (from @BotFather)
OpenAI API Key