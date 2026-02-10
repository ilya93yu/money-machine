# 🚀 ДЕПЛОЙ НА TIMEWEB СЕРВЕР

## 📋 Информация о сервере:

- **IP**: 85.239.58.151
- **ОС**: Ubuntu 24.04
- **CPU**: 2 cores, 3.3 GHz
- **RAM**: 2 GB
- **Disk**: 40 GB NVMe
- **Статус**: ✅ Работает

---

## 🎯 БЫСТРЫЙ ДЕПЛОЙ (АВТОМАТИЧЕСКИЙ)

### Вариант 1: Автоматический скрипт (Linux/Mac)

```bash
cd deployment
chmod +x deploy.sh
./deploy.sh
```

Скрипт автоматически:
- Создаст архив проекта
- Скопирует на сервер
- Установит зависимости
- Настроит systemd сервисы
- Создаст .env файл

---

### Вариант 2: Ручной деплой (Windows/любая ОС)

#### ШАГ 1: Подключиться к серверу

```bash
ssh root@85.239.58.151
# Пароль: w9G^ezACro_LdW
```

#### ШАГ 2: Установить зависимости

```bash
# Обновить систему
apt update && apt upgrade -y

# Установить Python и зависимости
apt install -y python3 python3-pip python3-venv git

# Установить Docker (опционально)
apt install -y docker.io docker-compose
```

#### ШАГ 3: Клонировать проект

**Вариант A: Через Git (если залили на GitHub)**
```bash
cd /root
git clone https://github.com/yourusername/money-machine.git
cd money-machine
```

**Вариант Б: Загрузить архив вручную**
```bash
# На локальном компьютере:
cd "C:\Users\user\Desktop\гайд\money-machine"
tar -czf money-machine.tar.gz .

# Скопировать на сервер (через WinSCP или scp)
scp money-machine.tar.gz root@85.239.58.151:/root/

# На сервере:
cd /root
tar -xzf money-machine.tar.gz
```

#### ШАГ 4: Настроить виртуальное окружение

```bash
cd /root/money-machine

# Создать venv
python3 -m venv venv
source venv/bin/activate

# Установить зависимости
pip install --upgrade pip
pip install python-telegram-bot==20.7 anthropic==0.18.1 python-dotenv==1.0.0 Flask==3.0.0 schedule
```

#### ШАГ 5: Настроить .env

```bash
cp config/.env.example config/.env
nano config/.env
```

Заполнить:
```
TELEGRAM_BOT_TOKEN=ваш_токен
CLAUDE_API_KEY=ваш_ключ
ADMIN_USER_ID=ваш_telegram_id
TELEGRAM_CHANNEL_IDS=@канал1,@канал2
```

Сохранить: `Ctrl+O`, `Enter`, `Ctrl+X`

#### ШАГ 6: Создать systemd сервисы

```bash
# Telegram Bot
cat > /etc/systemd/system/money-machine-bot.service << 'EOF'
[Unit]
Description=Money Machine Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/bots
ExecStart=/root/money-machine/venv/bin/python telegram_ai_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Telegram Channels
cat > /etc/systemd/system/money-machine-channels.service << 'EOF'
[Unit]
Description=Money Machine Channels
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/agents
ExecStart=/root/money-machine/venv/bin/python auto_channel_manager.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Dashboard
cat > /etc/systemd/system/money-machine-dashboard.service << 'EOF'
[Unit]
Description=Money Machine Dashboard
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/money-machine/dashboard
ExecStart=/root/money-machine/venv/bin/python master_control.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload
```

#### ШАГ 7: Запустить сервисы

```bash
# Запустить
systemctl start money-machine-bot
systemctl start money-machine-channels
systemctl start money-machine-dashboard

# Включить автозапуск
systemctl enable money-machine-bot
systemctl enable money-machine-channels
systemctl enable money-machine-dashboard

# Проверить статус
systemctl status money-machine-bot
systemctl status money-machine-channels
systemctl status money-machine-dashboard
```

#### ШАГ 8: Проверить работу

```bash
# Логи
journalctl -u money-machine-bot -f
journalctl -u money-machine-channels -f
journalctl -u money-machine-dashboard -f
```

Открыть в браузере:
```
http://85.239.58.151:8000
```

---

## 🔧 УПРАВЛЕНИЕ СИСТЕМОЙ

### Остановить:
```bash
systemctl stop money-machine-bot
systemctl stop money-machine-channels
systemctl stop money-machine-dashboard
```

### Перезапустить:
```bash
systemctl restart money-machine-bot
systemctl restart money-machine-channels
systemctl restart money-machine-dashboard
```

### Посмотреть логи:
```bash
# Последние 100 строк
journalctl -u money-machine-bot -n 100

# В реальном времени
journalctl -u money-machine-dashboard -f
```

### Обновить код:
```bash
cd /root/money-machine
git pull  # если через git
systemctl restart money-machine-*
```

---

## 🌐 НАСТРОЙКА ДОСТУПА

### Открыть порт 8000:
```bash
ufw allow 8000/tcp
ufw reload
```

### Настроить Nginx (опционально):
```bash
apt install -y nginx

cat > /etc/nginx/sites-available/money-machine << 'EOF'
server {
    listen 80;
    server_name 85.239.58.151;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

ln -s /etc/nginx/sites-available/money-machine /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

Теперь доступно на: `http://85.239.58.151`

---

## 📊 МОНИТОРИНГ

### Проверка работы:
```bash
# CPU/RAM
top

# Disk
df -h

# Процессы Python
ps aux | grep python

# Сетевые подключения
netstat -tulpn | grep python
```

---

## ✅ ГОТОВО!

После деплоя система работает 24/7 на сервере:

- 🤖 Telegram боты отвечают автоматом
- 📡 AI генерирует и постит в каналы
- 🎛️ Dashboard доступен: http://85.239.58.151:8000

**ВСЁ НА АВТОПИЛОТЕ!** 🚀
