"""
MONEY MACHINE DASHBOARD - Веб-панель для мониторинга всех доходов
Функции:
- Общий доход в реальном времени
- Статистика по каждому источнику
- Графики
- Управление системами
"""

from flask import Flask, render_template, jsonify
import sqlite3
from datetime import datetime, timedelta
import json

app = Flask(__name__)

class DashboardData:
    @staticmethod
    def get_telegram_stats():
        """Статистика Telegram бота"""
        try:
            conn = sqlite3.connect('../bots/bot_database.db')
            c = conn.cursor()

            c.execute('SELECT COUNT(*) FROM users WHERE datetime(subscription_end) > datetime("now")')
            active_subs = c.fetchone()[0]

            c.execute('SELECT SUM(total_spent) FROM users')
            total_revenue = c.fetchone()[0] or 0

            c.execute('SELECT SUM(amount) FROM transactions WHERE date(created_at) = date("now")')
            today_revenue = c.fetchone()[0] or 0

            c.execute('SELECT SUM(amount) FROM transactions WHERE strftime("%Y-%m", created_at) = strftime("%Y-%m", "now")')
            month_revenue = c.fetchone()[0] or 0

            conn.close()

            return {
                'active_subs': active_subs,
                'total_revenue': total_revenue,
                'today_revenue': today_revenue,
                'month_revenue': month_revenue,
                'mrr': active_subs * 300  # Упрощенный расчет
            }
        except:
            return {'active_subs': 0, 'total_revenue': 0, 'today_revenue': 0, 'month_revenue': 0, 'mrr': 0}

    @staticmethod
    def get_tiktok_stats():
        """Статистика TikTok Agent"""
        try:
            conn = sqlite3.connect('../agents/tiktok_agent.db')
            c = conn.cursor()

            c.execute('SELECT COUNT(*) FROM videos WHERE posted = 1')
            total_videos = c.fetchone()[0]

            c.execute('SELECT SUM(views) FROM videos')
            total_views = c.fetchone()[0] or 0

            c.execute('SELECT SUM(sales) FROM videos')
            total_sales = c.fetchone()[0] or 0

            c.execute('SELECT SUM(revenue) FROM videos WHERE date(created_at) = date("now")')
            today_revenue = c.fetchone()[0] or 0

            c.execute('SELECT SUM(revenue) FROM videos WHERE strftime("%Y-%m", created_at) = strftime("%Y-%m", "now")')
            month_revenue = c.fetchone()[0] or 0

            conn.close()

            return {
                'total_videos': total_videos,
                'total_views': total_views,
                'total_sales': total_sales,
                'today_revenue': today_revenue,
                'month_revenue': month_revenue
            }
        except:
            return {'total_videos': 0, 'total_views': 0, 'total_sales': 0, 'today_revenue': 0, 'month_revenue': 0}

    @staticmethod
    def get_funpay_stats():
        """Статистика FunPay (эмуляция)"""
        # В реальности - подключение к FunPay API или парсинг
        return {
            'total_sales': 28,
            'today_revenue': 2400,
            'month_revenue': 18500,
            'profit_margin': 0.3
        }

    @staticmethod
    def get_total_stats():
        """Общая статистика"""
        telegram = DashboardData.get_telegram_stats()
        tiktok = DashboardData.get_tiktok_stats()
        funpay = DashboardData.get_funpay_stats()

        total_today = telegram['today_revenue'] + tiktok['today_revenue'] + funpay['today_revenue']
        total_month = telegram['month_revenue'] + tiktok['month_revenue'] + funpay['month_revenue']

        return {
            'today_total': total_today,
            'month_total': total_month,
            'telegram': telegram,
            'tiktok': tiktok,
            'funpay': funpay
        }

@app.route('/')
def index():
    """Главная страница Dashboard"""
    stats = DashboardData.get_total_stats()
    return render_template('dashboard.html', stats=stats)

@app.route('/api/stats')
def api_stats():
    """API для получения статистики (для обновления в реальном времени)"""
    stats = DashboardData.get_total_stats()
    return jsonify(stats)

@app.route('/api/chart/revenue')
def chart_revenue():
    """Данные для графика доходов за последние 30 дней"""
    # Эмуляция данных
    dates = []
    revenues = []

    for i in range(30, 0, -1):
        date = (datetime.now() - timedelta(days=i)).strftime('%d.%m')
        dates.append(date)
        # Случайные данные для примера
        import random
        revenues.append(random.randint(1000, 5000))

    return jsonify({
        'labels': dates,
        'data': revenues
    })

if __name__ == '__main__':
    print("🌐 Dashboard запущен на http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
