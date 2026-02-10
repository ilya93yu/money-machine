"""
SETUP - Настройка автономной системы за 5 минут
"""

import sqlite3
import os

def setup_channels():
    """Создать каналы в БД"""
    conn = sqlite3.connect('auto_channels.db')
    c = conn.cursor()

    # Примеры каналов для запуска
    channels_to_add = [
        ('@your_finance_channel', 'Финансы и Инвестиции', 'finance'),
        ('@your_business_channel', 'Бизнес и Стартапы', 'business'),
        ('@your_tech_channel', 'AI и Технологии', 'tech'),
        ('@your_psych_channel', 'Психология и Рост', 'psychology'),
    ]

    for channel_id, name, niche in channels_to_add:
        try:
            c.execute('''INSERT OR IGNORE INTO channels (channel_id, channel_name, niche)
                        VALUES (?, ?, ?)''', (channel_id, name, niche))
            print(f"✅ Канал добавлен: {name} ({channel_id})")
        except Exception as e:
            print(f"❌ Ошибка: {e}")

    conn.commit()
    conn.close()

    print("\n🎉 Настройка завершена!")
    print("\n📝 СЛЕДУЮЩИЕ ШАГИ:")
    print("1. Создайте Telegram каналы (в приложении Telegram)")
    print("2. Добавьте вашего бота (@YourBot) как администратора каналов")
    print("3. Замените '@your_*_channel' на реальные ID каналов в коде")
    print("4. Запустите: python auto_channel_manager.py")

if __name__ == '__main__':
    print("🚀 SETUP: Автономная система Telegram каналов\n")
    setup_channels()
