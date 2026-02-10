"""
TIKTOK AI AGENT - Автоматическая генерация и постинг видео
Функции:
- Автоматический подбор товаров TikTok Shop
- Генерация скриптов через Claude AI
- Создание видео (интеграция с CapCut API)
- Автопостинг по расписанию
- Мониторинг статистики
"""

import os
import logging
import asyncio
from datetime import datetime, timedelta
import anthropic
from dotenv import load_dotenv
import json
import random
import sqlite3

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
TIKTOK_ACCOUNTS = json.loads(os.getenv('TIKTOK_ACCOUNTS', '[]'))

class TikTokAgent:
    def __init__(self):
        self.claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
        self.init_db()

    def init_db(self):
        """Инициализация базы данных"""
        conn = sqlite3.connect('tiktok_agent.db')
        c = conn.cursor()

        # Таблица товаров
        c.execute('''CREATE TABLE IF NOT EXISTS products
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      product_id TEXT UNIQUE,
                      title TEXT,
                      price REAL,
                      commission REAL,
                      sales INTEGER,
                      category TEXT,
                      affiliate_link TEXT,
                      added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # Таблица видео
        c.execute('''CREATE TABLE IF NOT EXISTS videos
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      product_id TEXT,
                      account_name TEXT,
                      script TEXT,
                      video_path TEXT,
                      posted BOOLEAN DEFAULT 0,
                      views INTEGER DEFAULT 0,
                      clicks INTEGER DEFAULT 0,
                      sales INTEGER DEFAULT 0,
                      revenue REAL DEFAULT 0,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      posted_at TIMESTAMP,
                      FOREIGN KEY(product_id) REFERENCES products(product_id))''')

        conn.commit()
        conn.close()

    async def find_products(self, category='all', min_commission=10, min_sales=100):
        """Поиск товаров TikTok Shop"""
        # Эмуляция API TikTok Shop (в реальности нужен API key)
        # https://seller.tiktok.com/api/products

        sample_products = [
            {
                'product_id': 'PROJ_001',
                'title': 'Mini Projector HD 1080P',
                'price': 2999,
                'commission': 15,
                'sales': 1247,
                'category': 'Electronics'
            },
            {
                'product_id': 'LED_MASK_001',
                'title': 'LED Face Mask Beauty',
                'price': 1999,
                'commission': 20,
                'sales': 3421,
                'category': 'Beauty'
            },
            {
                'product_id': 'BLEND_001',
                'title': 'Portable Mini Blender',
                'price': 1499,
                'commission': 18,
                'sales': 891,
                'category': 'Kitchen'
            }
        ]

        logger.info(f"🔍 Найдено {len(sample_products)} товаров")
        return sample_products

    async def generate_script(self, product):
        """Генерация скрипта для видео через Claude AI"""
        prompt = f"""
Ты эксперт по вирусным TikTok видео.

Создай ОДИН короткий скрипт для 30-секундного видео-обзора этого товара:

Товар: {product['title']}
Цена: {product['price']}₽
Категория: {product['category']}

Скрипт должен быть:
- [0-3с]: ШОКИРУЮЩИЙ хук (НЕ ИСПОЛЬЗУЙ заезженные фразы!)
- [3-20с]: Демонстрация главного преимущества
- [20-25с]: 2 дополнительных преимущества
- [25-30с]: Сильный CTA - "Ссылка в описании!" + urgency

Стиль: энергичный, молодежный, эмоциональный.

ВАЖНО: Напиши ТОЛЬКО скрипт, без объяснений!
"""

        try:
            message = self.claude_client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )

            script = message.content[0].text.strip()
            logger.info(f"✅ Скрипт сгенерирован для {product['title']}")
            return script

        except Exception as e:
            logger.error(f"❌ Ошибка генерации скрипта: {e}")
            return None

    async def generate_caption(self, product):
        """Генерация caption для TikTok"""
        prompt = f"""
Создай вирусный caption для TikTok про {product['title']}.

Требования:
- 1-2 предложения макс
- Эмодзи
- Призыв кликнуть по ссылке
- Хэштеги: #tiktokshop #musthave #fyp

Напиши ТОЛЬКО caption!
"""

        try:
            message = self.claude_client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=256,
                messages=[{"role": "user", "content": prompt}]
            )

            caption = message.content[0].text.strip()
            return caption

        except Exception as e:
            logger.error(f"❌ Ошибка генерации caption: {e}")
            return f"{product['title']} 🔥 Ссылка в описании! #tiktokshop #fyp"

    def save_product(self, product):
        """Сохранить товар в БД"""
        conn = sqlite3.connect('tiktok_agent.db')
        c = conn.cursor()

        try:
            c.execute('''INSERT OR IGNORE INTO products
                        (product_id, title, price, commission, sales, category, affiliate_link)
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                     (product['product_id'], product['title'], product['price'],
                      product['commission'], product['sales'], product['category'],
                      f"https://tiktok.com/shop/{product['product_id']}"))
            conn.commit()
        except Exception as e:
            logger.error(f"Ошибка сохранения товара: {e}")
        finally:
            conn.close()

    def save_video(self, product_id, account, script):
        """Сохранить видео в БД"""
        conn = sqlite3.connect('tiktok_agent.db')
        c = conn.cursor()

        c.execute('''INSERT INTO videos (product_id, account_name, script)
                    VALUES (?, ?, ?)''', (product_id, account, script))
        conn.commit()
        video_id = c.lastrowid
        conn.close()

        return video_id

    async def create_video(self, product, script):
        """Создание видео (эмуляция, в реале - CapCut API или FFmpeg)"""
        # В реальности здесь была бы интеграция с:
        # - CapCut API (если есть доступ)
        # - FFmpeg для монтажа
        # - ElevenLabs для озвучки
        # - Runway ML для генерации видео

        logger.info(f"🎬 [ЭМУЛЯЦИЯ] Создание видео для {product['title']}...")
        await asyncio.sleep(2)  # Имитация времени создания

        video_path = f"videos/{product['product_id']}_{datetime.now().timestamp()}.mp4"
        logger.info(f"✅ Видео создано: {video_path}")

        return video_path

    async def post_to_tiktok(self, account, video_path, caption, product_link):
        """Постинг видео на TikTok (эмуляция)"""
        # В реальности - TikTok API или автоматизация через Selenium/Playwright

        logger.info(f"📤 [ЭМУЛЯЦИЯ] Постинг на аккаунт {account}...")
        logger.info(f"   Caption: {caption[:50]}...")
        logger.info(f"   Video: {video_path}")
        logger.info(f"   Product: {product_link}")

        await asyncio.sleep(1)

        # Эмуляция успешного постинга
        post_id = f"POST_{random.randint(1000000, 9999999)}"
        logger.info(f"✅ Видео опубликовано! ID: {post_id}")

        return post_id

    async def run_daily_cycle(self):
        """Ежедневный цикл работы агента"""
        logger.info("🚀 Запуск ежедневного цикла TikTok Agent...")

        # 1. Найти товары
        products = await self.find_products(min_commission=12, min_sales=500)

        # 2. Для каждого товара создать видео
        for product in products:
            logger.info(f"\n{'='*50}")
            logger.info(f"📦 Обработка товара: {product['title']}")

            # Сохранить товар
            self.save_product(product)

            # Сгенерировать скрипт
            script = await self.generate_script(product)
            if not script:
                continue

            # Сгенерировать caption
            caption = await self.generate_caption(product)

            # Создать видео (эмуляция)
            video_path = await self.create_video(product, script)

            # Сохранить в БД
            video_id = self.save_video(product['product_id'], 'account_1', script)

            # Постинг на TikTok (эмуляция)
            product_link = f"https://tiktok.com/shop/{product['product_id']}"
            post_id = await self.post_to_tiktok('account_1', video_path, caption, product_link)

            # Пауза между видео
            await asyncio.sleep(5)

        logger.info("\n✅ Ежедневный цикл завершен!")

    async def get_stats(self):
        """Получить статистику"""
        conn = sqlite3.connect('tiktok_agent.db')
        c = conn.cursor()

        c.execute('SELECT COUNT(*) FROM videos WHERE posted = 1')
        total_videos = c.fetchone()[0]

        c.execute('SELECT SUM(views) FROM videos')
        total_views = c.fetchone()[0] or 0

        c.execute('SELECT SUM(sales) FROM videos')
        total_sales = c.fetchone()[0] or 0

        c.execute('SELECT SUM(revenue) FROM videos')
        total_revenue = c.fetchone()[0] or 0

        conn.close()

        stats = {
            'total_videos': total_videos,
            'total_views': total_views,
            'total_sales': total_sales,
            'total_revenue': total_revenue
        }

        return stats

async def main():
    """Главная функция"""
    agent = TikTokAgent()

    # Запуск ежедневного цикла
    await agent.run_daily_cycle()

    # Показать статистику
    stats = await agent.get_stats()
    logger.info(f"\n📊 СТАТИСТИКА:")
    logger.info(f"   Видео создано: {stats['total_videos']}")
    logger.info(f"   Просмотров: {stats['total_views']}")
    logger.info(f"   Продаж: {stats['total_sales']}")
    logger.info(f"   Доход: {stats['total_revenue']}₽")

if __name__ == '__main__':
    asyncio.run(main())
