"""
Автоматический деплой Money Machine на Timeweb сервер
Работает на Windows/Linux/Mac
"""

import paramiko
import os
import sys
from pathlib import Path

# Конфигурация сервера
SERVER_IP = "85.239.58.151"
SERVER_USER = "root"
SERVER_PASS = "w9G^ezACro_LdW"
PROJECT_PATH = "/root/money-machine"

def deploy():
    """Деплой проекта на сервер"""
    print("DEPLOY MONEY MACHINE TO TIMEWEB SERVER")
    print("=" * 50)
    print(f"Server: {SERVER_IP}")
    print()

    # Подключение к серверу
    print("[1/7] Подключение к серверу...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(SERVER_IP, username=SERVER_USER, password=SERVER_PASS)
        print("OK Connected!")
    except Exception as e:
        print(f"ERROR Connection failed: {e}")
        return

    # 1. Создание директории проекта
    print("\n[2/7] Создание директории проекта...")
    commands = [
        f"mkdir -p {PROJECT_PATH}",
        f"cd {PROJECT_PATH}",
    ]
    exec_commands(ssh, commands)

    # 2. Установка зависимостей
    print("\n[3/7] Установка зависимостей...")
    commands = [
        "apt update",
        "apt install -y python3 python3-pip python3-venv git",
    ]
    exec_commands(ssh, commands)

    # 3. Создание виртуального окружения
    print("\n[4/7] Создание виртуального окружения...")
    commands = [
        f"cd {PROJECT_PATH}",
        "python3 -m venv venv",
    ]
    exec_commands(ssh, commands)

    # 4. Копирование файлов
    print("\n[5/7] Копирование файлов на сервер...")
    sftp = ssh.open_sftp()

    local_path = Path(__file__).parent.parent
    remote_path = PROJECT_PATH

    files_to_copy = [
        'bots/telegram_ai_bot.py',
        'bots/requirements.txt',
        'agents/auto_channel_manager.py',
        'agents/setup_channels.py',
        'dashboard/master_control.py',
        'dashboard/app.py',
        'dashboard/templates/master_dashboard.html',
        'dashboard/templates/dashboard.html',
        'config/.env.example',
        'README.md',
        'START_GUIDE.md',
    ]

    for file in files_to_copy:
        local_file = local_path / file
        remote_file = f"{remote_path}/{file}"

        # Создать директорию если нужно
        remote_dir = os.path.dirname(remote_file)
        try:
            sftp.stat(remote_dir)
        except:
            exec_commands(ssh, [f"mkdir -p {remote_dir}"])

        try:
            sftp.put(str(local_file), remote_file)
            print(f"  ✅ {file}")
        except Exception as e:
            print(f"  ⚠️  {file}: {e}")

    sftp.close()

    # 5. Установка Python пакетов
    print("\n[6/7] Установка Python пакетов...")
    commands = [
        f"cd {PROJECT_PATH}",
        "source venv/bin/activate",
        "pip install --upgrade pip",
        "pip install python-telegram-bot==20.7 anthropic==0.18.1 python-dotenv==1.0.0 Flask==3.0.0 schedule",
    ]
    exec_commands(ssh, commands)

    # 6. Создание .env файла
    print("\n[7/7] Создание .env файла...")
    env_content = """# ВАЖНО: Заполните эти значения!

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_USER_ID=your_telegram_id

# Claude AI
CLAUDE_API_KEY=your_claude_api_key

# Telegram Channels
TELEGRAM_CHANNEL_IDS=@channel1,@channel2

# Database
DATABASE_PATH=/root/money-machine/data

# Dashboard
FLASK_PORT=8000
"""

    commands = [
        f"cd {PROJECT_PATH}/config",
        f"cat > .env << 'EOF'\n{env_content}\nEOF",
    ]
    exec_commands(ssh, commands)

    ssh.close()

    print("\n" + "=" * 50)
    print("✅ ДЕПЛОЙ ЗАВЕРШЕН!")
    print("=" * 50)
    print()
    print("📝 СЛЕДУЮЩИЕ ШАГИ:")
    print()
    print("1. Подключитесь к серверу:")
    print(f"   ssh {SERVER_USER}@{SERVER_IP}")
    print(f"   Пароль: {SERVER_PASS}")
    print()
    print("2. Заполните .env файл:")
    print(f"   nano {PROJECT_PATH}/config/.env")
    print()
    print("3. Запустите боты:")
    print(f"   cd {PROJECT_PATH}/bots")
    print("   source ../venv/bin/activate")
    print("   nohup python telegram_ai_bot.py &")
    print()
    print("4. Запустите каналы:")
    print(f"   cd {PROJECT_PATH}/agents")
    print("   nohup python auto_channel_manager.py &")
    print()
    print("5. Запустите Dashboard:")
    print(f"   cd {PROJECT_PATH}/dashboard")
    print("   nohup python master_control.py &")
    print()
    print("6. Откройте Dashboard:")
    print(f"   http://{SERVER_IP}:8000")
    print()

def exec_commands(ssh, commands):
    """Выполнить команды на сервере"""
    for cmd in commands:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        exit_status = stdout.channel.recv_exit_status()

        if exit_status != 0:
            error = stderr.read().decode()
            if error and 'warning' not in error.lower():
                print(f"  ⚠️  {cmd}: {error[:100]}")
        else:
            print(f"  ✅ {cmd}")

if __name__ == '__main__':
    try:
        import paramiko
    except ImportError:
        print("❌ Нужно установить paramiko:")
        print("   pip install paramiko")
        sys.exit(1)

    deploy()
