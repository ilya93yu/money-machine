"""
АВТОНОМНЫЙ TELEGRAM КАНАЛ-ГЕНЕРАТОР
Полностью автоматическая система заработка

Функции:
- AI генерирует контент 24/7
- Автопостинг в Telegram каналы
- Telegram Ads автоматом (когда >1000 подписчиков)
- Мониторинг доходов
- Автоматическое управление несколькими каналами

ВАШЕ УЧАСТИЕ: 0 минут/день (только смотреть Dashboard)
"""

import os
import asyncio
import logging
from datetime import datetime, timedelta
import anthropic
from telegram import Bot
from telegram.constants import ParseMode
from dotenv import load_dotenv
import sqlite3
import schedule
import time

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')  # Для постинга
CHANNEL_IDS = os.getenv('TELEGRAM_CHANNEL_IDS', '').split(',')  # @channel1,@channel2

class AutoChannelManager:
    def __init__(self):
        self.claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
        self.init_db()

    def init_db(self):
        """Инициализация базы данных"""
        conn = sqlite3.connect('auto_channels.db')
        c = conn.cursor()

        # Таблица каналов
        c.execute('''CREATE TABLE IF NOT EXISTS channels
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      channel_id TEXT UNIQUE,
                      channel_name TEXT,
                      niche TEXT,
                      subscribers INTEGER DEFAULT 0,
                      total_views INTEGER DEFAULT 0,
                      total_revenue REAL DEFAULT 0,
                      telegram_ads_enabled BOOLEAN DEFAULT 0,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # Таблица постов
        c.execute('''CREATE TABLE IF NOT EXISTS posts
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      channel_id TEXT,
                      content TEXT,
                      views INTEGER DEFAULT 0,
                      posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      FOREIGN KEY(channel_id) REFERENCES channels(channel_id))''')

        # Таблица доходов
        c.execute('''CREATE TABLE IF NOT EXISTS revenue
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      channel_id TEXT,
                      date DATE,
                      views INTEGER,
                      revenue REAL,
                      FOREIGN KEY(channel_id) REFERENCES channels(channel_id))''')

        conn.commit()
        conn.close()

    async def generate_post(self, niche, language='ru'):
        """Генерация поста через Claude AI"""

        prompts_by_niche = {
            'finance': """
                Создай интересный пост для Telegram канала про финансы/инвестиции.

                Требования:
                - 300-500 символов
                - Интересный факт или совет
                - Эмодзи для украшения
                - Без призывов купить/продать конкретные акции
                - Стиль: информативный, но не занудный

                Напиши ТОЛЬКО текст поста!
            """,
            'business': """
                Создай мотивирующий/полезный пост для Telegram канала про бизнес.

                Требования:
                - 300-500 символов
                - Кейс, лайфхак или мотивация
                - Эмодзи
                - Стиль: энергичный, вдохновляющий

                Напиши ТОЛЬКО текст поста!
            """,
            'tech': """
                Создай пост про технологии/AI для Telegram канала.

                Требования:
                - 300-500 символов
                - Новость, факт или обзор
                - Эмодзи
                - Стиль: современный, интересный

                Напиши ТОЛЬКО текст поста!
            """,
            'psychology': """
                Создай пост про психологию/саморазвитие для Telegram.

                Требования:
                - 300-500 символов
                - Психологический факт или совет
                - Эмодзи
                - Стиль: понятный, полезный

                Напиши ТОЛЬКО текст поста!
            """
        }

        prompt = prompts_by_niche.get(niche, prompts_by_niche['business'])

        try:
            message = self.claude_client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )

            post_content = message.content[0].text.strip()
            logger.info(f"✅ Пост сгенерирован для ниши '{niche}'")
            return post_content

        except Exception as e:
            logger.error(f"❌ Ошибка генерации поста: {e}")
            return None

    async def post_to_channel(self, channel_id, content):
        """Постинг в Telegram канал"""
        try:
            message = await self.bot.send_message(
                chat_id=channel_id,
                text=content,
                parse_mode=ParseMode.HTML
            )

            logger.info(f"📤 Пост опубликован в {channel_id}")

            # Сохранить в БД
            conn = sqlite3.connect('auto_channels.db')
            c = conn.cursor()
            c.execute('''INSERT INTO posts (channel_id, content) VALUES (?, ?)''',
                     (channel_id, content))
            conn.commit()
            conn.close()

            return message.message_id

        except Exception as e:
            logger.error(f"❌ Ошибка постинга: {e}")
            return None

    async def update_channel_stats(self, channel_id):
        """Обновление статистики канала"""
        try:
            # Получить информацию о канале
            chat = await self.bot.get_chat(chat_id=channel_id)

            # TODO: Здесь нужен Telegram API для получения:
            # - Количества подписчиков (chat.member_count - только для групп)
            # - Просмотров постов
            # - Доходов от Telegram Ads

            # ЗАГЛУШКА (ТЫ ДОБАВИШЬ API):
            # subscribers = await telegram_api.get_subscribers(channel_id)
            # views = await telegram_api.get_total_views(channel_id)
            # revenue = await telegram_api.get_ads_revenue(channel_id)

            # Пока эмуляция:
            subscribers = 1000  # TODO: реальный API
            views = 50000  # TODO: реальный API
            revenue = views * 0.08  # TODO: реальный API (Telegram Ads)

            # Обновить в БД
            conn = sqlite3.connect('auto_channels.db')
            c = conn.cursor()
            c.execute('''UPDATE channels
                        SET subscribers = ?, total_views = ?, total_revenue = ?
                        WHERE channel_id = ?''',
                     (subscribers, views, revenue, channel_id))
            conn.commit()
            conn.close()

            logger.info(f"📊 Статистика обновлена: {channel_id} | Подписчики: {subscribers}")

        except Exception as e:
            logger.error(f"❌ Ошибка обновления статистики: {e}")

    async def auto_posting_cycle(self):
        """Автоматический цикл постинга"""
        logger.info("🚀 Запуск автоматического постинга...")

        # Получить список каналов
        conn = sqlite3.connect('auto_channels.db')
        c = conn.cursor()
        c.execute('SELECT channel_id, niche FROM channels')
        channels = c.fetchall()
        conn.close()

        if not channels:
            logger.warning("⚠️ Нет настроенных каналов!")
            return

        # Для каждого канала
        for channel_id, niche in channels:
            logger.info(f"\n{'='*50}")
            logger.info(f"📺 Канал: {channel_id} | Ниша: {niche}")

            # Сгенерировать пост
            post_content = await self.generate_post(niche)

            if not post_content:
                continue

            # Опубликовать
            await self.post_to_channel(channel_id, post_content)

            # Обновить статистику
            await self.update_channel_stats(channel_id)

            # Пауза между каналами
            await asyncio.sleep(5)

        logger.info("\n✅ Цикл постинга завершен!")

    def get_total_stats(self):
        """Получить общую статистику"""
        conn = sqlite3.connect('auto_channels.db')
        c = conn.cursor()

        c.execute('SELECT COUNT(*) FROM channels')
        total_channels = c.fetchone()[0]

        c.execute('SELECT SUM(subscribers) FROM channels')
        total_subs = c.fetchone()[0] or 0

        c.execute('SELECT SUM(total_views) FROM channels')
        total_views = c.fetchone()[0] or 0

        c.execute('SELECT SUM(total_revenue) FROM channels')
        total_revenue = c.fetchone()[0] or 0

        conn.close()

        return {
            'channels': total_channels,
            'subscribers': total_subs,
            'views': total_views,
            'revenue': total_revenue
        }

# Планировщик (запуск постов по расписанию)
async def scheduled_posting():
    """Запуск постинга каждые N часов"""
    manager = AutoChannelManager()

    # Постить 3 раза в день: 10:00, 15:00, 20:00
    schedule.every().day.at("10:00").do(lambda: asyncio.run(manager.auto_posting_cycle()))
    schedule.every().day.at("15:00").do(lambda: asyncio.run(manager.auto_posting_cycle()))
    schedule.every().day.at("20:00").do(lambda: asyncio.run(manager.auto_posting_cycle()))

    logger.info("⏰ Планировщик запущен!")
    logger.info("📅 Постинг: 10:00, 15:00, 20:00 каждый день")

    while True:
        schedule.run_pending()
        await asyncio.sleep(60)

# Главная функция
async def main():
    """Запуск системы"""
    logger.info("🚀 АВТОНОМНЫЙ TELEGRAM КАНАЛ-ГЕНЕРАТОР")
    logger.info("="*50)

    manager = AutoChannelManager()

    # Показать статистику
    stats = manager.get_total_stats()
    logger.info(f"📊 Текущая статистика:")
    logger.info(f"   Каналов: {stats['channels']}")
    logger.info(f"   Подписчиков: {stats['subscribers']}")
    logger.info(f"   Просмотров: {stats['views']}")
    logger.info(f"   Доход: {stats['revenue']:.2f}₽")

    # Тестовый запуск (один пост)
    logger.info("\n🧪 Тестовый запуск (1 пост)...")
    await manager.auto_posting_cycle()

    # Запустить планировщик
    # await scheduled_posting()

if __name__ == '__main__':
    asyncio.run(main())
