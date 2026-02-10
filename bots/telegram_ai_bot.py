"""
TELEGRAM AI BOT - Автоматизированный бот с AI и платежами
Функции:
- AI-ассистент (ChatGPT/Claude)
- Платные подписки (ЮMoney, Криптовалюта)
- Автоответы
- Статистика
"""

import os
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
import anthropic
from dotenv import load_dotenv
import sqlite3
import asyncio

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', '0'))

# Цены подписок
SUBSCRIPTION_PRICES = {
    'trial': 0,
    'monthly': 300,
    'quarterly': 800,
    'yearly': 2500
}

# База данных
def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()

    # Таблица пользователей
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY,
                  username TEXT,
                  first_name TEXT,
                  subscription_type TEXT DEFAULT 'trial',
                  subscription_end TIMESTAMP,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  total_requests INTEGER DEFAULT 0,
                  total_spent REAL DEFAULT 0)''')

    # Таблица транзакций
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  amount REAL,
                  subscription_type TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(user_id) REFERENCES users(user_id))''')

    # Таблица запросов (для статистики)
    c.execute('''CREATE TABLE IF NOT EXISTS requests
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  request_text TEXT,
                  response_text TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(user_id) REFERENCES users(user_id))''')

    conn.commit()
    conn.close()

# Работа с пользователями
class UserManager:
    @staticmethod
    def get_or_create_user(user_id, username, first_name):
        """Получить или создать пользователя"""
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()

        c.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = c.fetchone()

        if not user:
            # Триал на 7 дней
            trial_end = datetime.now() + timedelta(days=7)
            c.execute('''INSERT INTO users (user_id, username, first_name, subscription_type, subscription_end)
                        VALUES (?, ?, ?, ?, ?)''',
                     (user_id, username, first_name, 'trial', trial_end))
            conn.commit()

        conn.close()

    @staticmethod
    def check_subscription(user_id):
        """Проверить активность подписки"""
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()

        c.execute('SELECT subscription_type, subscription_end FROM users WHERE user_id = ?', (user_id,))
        result = c.fetchone()
        conn.close()

        if not result:
            return False

        sub_type, sub_end = result

        if sub_type == 'trial':
            return datetime.now() < datetime.fromisoformat(sub_end)

        return datetime.now() < datetime.fromisoformat(sub_end)

    @staticmethod
    def update_subscription(user_id, sub_type, amount):
        """Обновить подписку пользователя"""
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()

        # Рассчитать дату окончания
        if sub_type == 'monthly':
            end_date = datetime.now() + timedelta(days=30)
        elif sub_type == 'quarterly':
            end_date = datetime.now() + timedelta(days=90)
        elif sub_type == 'yearly':
            end_date = datetime.now() + timedelta(days=365)

        c.execute('''UPDATE users
                     SET subscription_type = ?, subscription_end = ?, total_spent = total_spent + ?
                     WHERE user_id = ?''',
                 (sub_type, end_date, amount, user_id))

        # Добавить транзакцию
        c.execute('''INSERT INTO transactions (user_id, amount, subscription_type)
                     VALUES (?, ?, ?)''', (user_id, amount, sub_type))

        conn.commit()
        conn.close()

    @staticmethod
    def increment_requests(user_id):
        """Увеличить счетчик запросов"""
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()
        c.execute('UPDATE users SET total_requests = total_requests + 1 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()

# AI ассистент (Claude)
class AIAssistant:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

    async def get_response(self, user_message, user_id):
        """Получить ответ от Claude AI"""
        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": user_message
                }]
            )

            response_text = message.content[0].text

            # Сохранить в БД
            conn = sqlite3.connect('bot_database.db')
            c = conn.cursor()
            c.execute('''INSERT INTO requests (user_id, request_text, response_text)
                        VALUES (?, ?, ?)''', (user_id, user_message, response_text))
            conn.commit()
            conn.close()

            return response_text

        except Exception as e:
            logger.error(f"AI Error: {e}")
            return "Извините, произошла ошибка. Попробуйте позже."

# Команды бота
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    UserManager.get_or_create_user(user.id, user.username, user.first_name)

    keyboard = [
        [InlineKeyboardButton("🤖 Попробовать AI", callback_data='try_ai')],
        [InlineKeyboardButton("💎 Подписки", callback_data='subscriptions')],
        [InlineKeyboardButton("📊 Моя статистика", callback_data='my_stats')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"👋 Привет, {user.first_name}!\n\n"
        f"Я AI-ассистент на базе Claude Sonnet 4.5.\n\n"
        f"🎁 У вас активен триал на 7 дней!\n\n"
        f"Просто напишите мне любой вопрос, и я помогу вам.",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений пользователя"""
    user_id = update.effective_user.id
    user_message = update.message.text

    # Проверить подписку
    if not UserManager.check_subscription(user_id):
        keyboard = [[InlineKeyboardButton("💎 Купить подписку", callback_data='subscriptions')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "⚠️ Ваша подписка истекла!\n\n"
            "Оформите подписку чтобы продолжить пользоваться ботом.",
            reply_markup=reply_markup
        )
        return

    # Отправить сообщение "печатает..."
    await update.message.chat.send_action("typing")

    # Получить ответ от AI
    ai = AIAssistant()
    response = await ai.get_response(user_message, user_id)

    # Увеличить счетчик
    UserManager.increment_requests(user_id)

    await update.message.reply_text(response)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий на кнопки"""
    query = update.callback_query
    await query.answer()

    if query.data == 'subscriptions':
        keyboard = [
            [InlineKeyboardButton("💰 Месяц - 300₽", callback_data='buy_monthly')],
            [InlineKeyboardButton("💰 3 месяца - 800₽", callback_data='buy_quarterly')],
            [InlineKeyboardButton("💰 Год - 2,500₽", callback_data='buy_yearly')],
            [InlineKeyboardButton("◀️ Назад", callback_data='back_start')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "💎 ПОДПИСКИ:\n\n"
            "• Месяц: 300₽\n"
            "• 3 месяца: 800₽ (скидка 33%)\n"
            "• Год: 2,500₽ (скидка 65%)\n\n"
            "Выберите подходящий тариф:",
            reply_markup=reply_markup
        )

    elif query.data.startswith('buy_'):
        sub_type = query.data.replace('buy_', '')
        amount = SUBSCRIPTION_PRICES.get(sub_type, 0)

        # Здесь должна быть интеграция с платежной системой (ЮMoney, Cryptomus и т.д.)
        # Пока просто эмуляция
        await query.edit_message_text(
            f"💳 ОПЛАТА {amount}₽\n\n"
            f"Для оплаты свяжитесь с @admin\n\n"
            f"После оплаты отправьте скриншот чека.",
        )

    elif query.data == 'my_stats':
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()
        c.execute('''SELECT subscription_type, subscription_end, total_requests, total_spent
                     FROM users WHERE user_id = ?''', (query.from_user.id,))
        stats = c.fetchone()
        conn.close()

        if stats:
            sub_type, sub_end, requests, spent = stats
            sub_end_date = datetime.fromisoformat(sub_end).strftime('%d.%m.%Y')

            await query.edit_message_text(
                f"📊 ВАША СТАТИСТИКА:\n\n"
                f"• Подписка: {sub_type}\n"
                f"• Активна до: {sub_end_date}\n"
                f"• Всего запросов: {requests}\n"
                f"• Потрачено: {spent}₽"
            )

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Статистика для админа"""
    if update.effective_user.id != ADMIN_USER_ID:
        await update.message.reply_text("⛔ Доступ запрещен")
        return

    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()

    # Общая статистика
    c.execute('SELECT COUNT(*) FROM users')
    total_users = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM users WHERE datetime(subscription_end) > datetime("now")')
    active_users = c.fetchone()[0]

    c.execute('SELECT SUM(total_spent) FROM users')
    total_revenue = c.fetchone()[0] or 0

    c.execute('SELECT SUM(amount) FROM transactions WHERE date(created_at) = date("now")')
    today_revenue = c.fetchone()[0] or 0

    conn.close()

    await update.message.reply_text(
        f"📊 СТАТИСТИКА БОТА:\n\n"
        f"👥 Всего пользователей: {total_users}\n"
        f"✅ Активных подписчиков: {active_users}\n"
        f"💰 Общий доход: {total_revenue:.0f}₽\n"
        f"💵 Доход сегодня: {today_revenue:.0f}₽\n"
    )

# Основная функция
def main():
    """Запуск бота"""
    # Инициализация БД
    init_db()

    # Создание приложения
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Добавление обработчиков
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", admin_stats))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button_callback))

    # Запуск бота
    logger.info("🤖 Telegram AI Bot запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
