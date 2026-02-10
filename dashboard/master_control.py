"""
MASTER CONTROL PANEL - Управление всей бизнес-системой
Единая точка контроля всех источников дохода
"""

from flask import Flask, render_template, jsonify, request
import sqlite3
from datetime import datetime
import json

app = Flask(__name__)

class MasterDashboard:
    """Мастер-панель управления всеми бизнесами"""

    @staticmethod
    def get_all_stats():
        """Получить статистику со ВСЕХ систем"""

        # 1. Telegram Боты
        telegram_bots = MasterDashboard._get_telegram_bots_stats()

        # 2. Telegram Каналы (автономные)
        telegram_channels = MasterDashboard._get_telegram_channels_stats()

        # 3. TikTok Shop
        tiktok = MasterDashboard._get_tiktok_stats()

        # 4. FunPay
        funpay = MasterDashboard._get_funpay_stats()

        # ИТОГО
        total_today = (
            telegram_bots['today_revenue'] +
            telegram_channels['today_revenue'] +
            tiktok['today_revenue'] +
            funpay['today_revenue']
        )

        total_month = (
            telegram_bots['month_revenue'] +
            telegram_channels['month_revenue'] +
            tiktok['month_revenue'] +
            funpay['month_revenue']
        )

        mrr = telegram_bots['mrr'] + telegram_channels['mrr']

        return {
            'total_today': total_today,
            'total_month': total_month,
            'total_mrr': mrr,
            'telegram_bots': telegram_bots,
            'telegram_channels': telegram_channels,
            'tiktok': tiktok,
            'funpay': funpay
        }

    @staticmethod
    def _get_telegram_bots_stats():
        """Статистика Telegram ботов"""
        try:
            conn = sqlite3.connect('../bots/bot_database.db')
            c = conn.cursor()

            c.execute('SELECT COUNT(*) FROM users WHERE datetime(subscription_end) > datetime("now")')
            active_subs = c.fetchone()[0]

            c.execute('SELECT SUM(amount) FROM transactions WHERE date(created_at) = date("now")')
            today_revenue = c.fetchone()[0] or 0

            c.execute('SELECT SUM(amount) FROM transactions WHERE strftime("%Y-%m", created_at) = strftime("%Y-%m", "now")')
            month_revenue = c.fetchone()[0] or 0

            conn.close()

            return {
                'active_subs': active_subs,
                'today_revenue': today_revenue,
                'month_revenue': month_revenue,
                'mrr': active_subs * 300
            }
        except:
            return {'active_subs': 0, 'today_revenue': 0, 'month_revenue': 0, 'mrr': 0}

    @staticmethod
    def _get_telegram_channels_stats():
        """Статистика автономных Telegram каналов"""
        try:
            conn = sqlite3.connect('../agents/auto_channels.db')
            c = conn.cursor()

            c.execute('SELECT COUNT(*) FROM channels')
            total_channels = c.fetchone()[0]

            c.execute('SELECT SUM(subscribers) FROM channels')
            total_subs = c.fetchone()[0] or 0

            c.execute('SELECT SUM(total_revenue) FROM channels')
            total_revenue = c.fetchone()[0] or 0

            # Today revenue (эмуляция, добавишь API)
            today_revenue = total_revenue * 0.03  # ~3% от общего за сегодня

            conn.close()

            return {
                'channels': total_channels,
                'subscribers': total_subs,
                'today_revenue': today_revenue,
                'month_revenue': total_revenue,
                'mrr': total_subs * 0.15  # Примерный MRR
            }
        except:
            return {'channels': 0, 'subscribers': 0, 'today_revenue': 0, 'month_revenue': 0, 'mrr': 0}

    @staticmethod
    def _get_tiktok_stats():
        """Статистика TikTok"""
        try:
            conn = sqlite3.connect('../agents/tiktok_agent.db')
            c = conn.cursor()

            c.execute('SELECT SUM(revenue) FROM videos WHERE date(created_at) = date("now")')
            today_revenue = c.fetchone()[0] or 0

            c.execute('SELECT SUM(revenue) FROM videos WHERE strftime("%Y-%m", created_at) = strftime("%Y-%m", "now")')
            month_revenue = c.fetchone()[0] or 0

            conn.close()

            return {
                'today_revenue': today_revenue,
                'month_revenue': month_revenue
            }
        except:
            return {'today_revenue': 0, 'month_revenue': 0}

    @staticmethod
    def _get_funpay_stats():
        """Статистика FunPay (заглушка, добавишь API)"""
        # TODO: Подключить FunPay API или парсинг
        return {
            'today_revenue': 2400,  # TODO: реальные данные
            'month_revenue': 48000   # TODO: реальные данные
        }

@app.route('/')
def index():
    """Главная страница Master Control Panel"""
    stats = MasterDashboard.get_all_stats()
    return render_template('master_dashboard.html', stats=stats)

@app.route('/api/stats')
def api_stats():
    """API для обновления статистики"""
    stats = MasterDashboard.get_all_stats()
    return jsonify(stats)

@app.route('/api/control/<system>/<action>', methods=['POST'])
def control_system(system, action):
    """Управление системами"""
    # TODO: Добавить управление
    # Например:
    # - Остановить/запустить TikTok Agent
    # - Добавить новый Telegram канал
    # - Пополнить баланс FunPay
    return jsonify({'status': 'ok', 'system': system, 'action': action})

if __name__ == '__main__':
    print("🎛️ MASTER CONTROL PANEL запущен!")
    print("📊 Dashboard: http://localhost:8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
