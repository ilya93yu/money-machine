@echo off
echo ========================================
echo   MONEY MACHINE - Quick Start
echo ========================================
echo.

echo [1/4] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.11+
    pause
    exit
)

echo.
echo [2/4] Installing dependencies...
pip install python-telegram-bot==20.7 anthropic==0.18.1 python-dotenv==1.0.0 Flask==3.0.0 schedule

echo.
echo [3/4] Checking .env file...
if not exist "config\.env" (
    echo WARNING: .env file not found!
    echo Please create config\.env from config\.env.example
    pause
    exit
)

echo.
echo [4/4] Starting services...
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak

echo.
echo ========================================
echo   All systems starting!
echo ========================================
echo.
echo - Telegram AI Bot: http://t.me/your_bot
echo - Master Control Panel: http://localhost:8000
echo.
echo Press Ctrl+C to stop all services
echo.

start "Telegram Bot" cmd /k "cd bots && python telegram_ai_bot.py"
timeout /t 2 /nobreak

start "Telegram Channels AI" cmd /k "cd agents && python auto_channel_manager.py"
timeout /t 2 /nobreak

start "Master Control Panel" cmd /k "cd dashboard && python master_control.py"
timeout /t 3 /nobreak

echo.
echo ========================================
echo   Opening Master Control Panel...
echo ========================================
start http://localhost:8000

echo.
echo All services started!
echo Check the opened windows for logs.
echo.
pause
