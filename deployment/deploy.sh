#!/bin/bash
# Автоматический деплой Money Machine на Timeweb сервер

set -e

SERVER_IP="85.239.58.151"
SERVER_USER="root"
SERVER_PASS="w9G^ezACro_LdW"
PROJECT_NAME="money-machine"

echo "🚀 ДЕПЛОЙ MONEY MACHINE НА СЕРВЕР"
echo "=================================="
echo ""
echo "Сервер: $SERVER_IP"
echo "Проект: $PROJECT_NAME"
echo ""

# 1. Подготовка локального репозитория
echo "[1/6] Подготовка локального репозитория..."
cd "$(dirname "$0")/.."
git add .
git commit -m "Update: готов к деплою" 2>/dev/null || echo "Нет изменений для коммита"

# 2. Создание архива проекта
echo "[2/6] Создание архива проекта..."
tar -czf money-machine.tar.gz \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.db' \
    --exclude='*.pyc' \
    --exclude='.env' \
    .

# 3. Копирование на сервер
echo "[3/6] Копирование на сервер..."
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no \
    money-machine.tar.gz \
    $SERVER_USER@$SERVER_IP:/root/

# 4. Распаковка и настройка на сервере
echo "[4/6] Настройка на сервере..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'ENDSSH'
    set -e

    echo "Распаковка проекта..."
    cd /root
    rm -rf money-machine
    mkdir -p money-machine
    tar -xzf money-machine.tar.gz -C money-machine
    cd money-machine

    echo "Установка зависимостей..."
    apt update
    apt install -y python3 python3-pip python3-venv docker.io docker-compose

    echo "Создание виртуального окружения..."
    python3 -m venv venv
    source venv/bin/activate

    echo "Установка Python пакетов..."
    pip install --upgrade pip
    pip install python-telegram-bot==20.7 anthropic==0.18.1 python-dotenv==1.0.0 Flask==3.0.0 schedule

    echo "Создание директорий..."
    mkdir -p data videos logs

    echo "✅ Настройка завершена!"
ENDSSH

# 5. Создание .env файла на сервере
echo "[5/6] Создание .env файла..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'ENDSSH'
    cat > /root/money-machine/config/.env << 'EOF'
# ВАЖНО: Заполните эти значения!

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_USER_ID=your_telegram_id

# Claude AI
CLAUDE_API_KEY=your_claude_api_key

# Telegram Channels (через запятую)
TELEGRAM_CHANNEL_IDS=@your_channel1,@your_channel2

# Database
DATABASE_PATH=/root/money-machine/data

# Dashboard
FLASK_SECRET_KEY=your_secret_key_$(date +%s)
FLASK_PORT=8000
EOF

    echo "⚠️  ВАЖНО: Не забудьте заполнить /root/money-machine/config/.env"
ENDSSH

# 6. Создание systemd сервисов
echo "[6/6] Создание systemd сервисов..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'ENDSSH'
    # Telegram Bot Service
    cat > /etc/systemd/system/money-machine-telegram-bot.service << 'EOF'
[Unit]
Description=Money Machine Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/bots
ExecStart=/root/money-machine/venv/bin/python telegram_ai_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    # Telegram Channels Service
    cat > /etc/systemd/system/money-machine-channels.service << 'EOF'
[Unit]
Description=Money Machine Telegram Channels AI
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/agents
ExecStart=/root/money-machine/venv/bin/python auto_channel_manager.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    # Master Control Panel Service
    cat > /etc/systemd/system/money-machine-dashboard.service << 'EOF'
[Unit]
Description=Money Machine Master Control Panel
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/dashboard
ExecStart=/root/money-machine/venv/bin/python master_control.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd
    systemctl daemon-reload

    echo "✅ Systemd сервисы созданы!"
    echo ""
    echo "Для запуска системы выполните:"
    echo "  systemctl start money-machine-telegram-bot"
    echo "  systemctl start money-machine-channels"
    echo "  systemctl start money-machine-dashboard"
    echo ""
    echo "Для автозапуска при перезагрузке:"
    echo "  systemctl enable money-machine-telegram-bot"
    echo "  systemctl enable money-machine-channels"
    echo "  systemctl enable money-machine-dashboard"
ENDSSH

echo ""
echo "=================================="
echo "✅ ДЕПЛОЙ ЗАВЕРШЕН!"
echo "=================================="
echo ""
echo "📝 СЛЕДУЮЩИЕ ШАГИ:"
echo ""
echo "1. Подключитесь к серверу:"
echo "   ssh root@$SERVER_IP"
echo "   Пароль: $SERVER_PASS"
echo ""
echo "2. Заполните .env файл:"
echo "   nano /root/money-machine/config/.env"
echo ""
echo "3. Запустите системы:"
echo "   systemctl start money-machine-telegram-bot"
echo "   systemctl start money-machine-channels"
echo "   systemctl start money-machine-dashboard"
echo ""
echo "4. Откройте Dashboard:"
echo "   http://$SERVER_IP:8000"
echo ""
echo "5. Проверьте статус:"
echo "   systemctl status money-machine-*"
echo ""
