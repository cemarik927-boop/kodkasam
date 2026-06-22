@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Telethon kurulumu kontrol ediliyor...
python -m pip install telethon
if errorlevel 1 (
  echo Python veya pip bulunamadı. Python kurulu olduğundan emin olun.
  pause
  exit /b 1
)
echo.
echo Telegram hesabi girisi aciliyor...
python telethon_login.py
pause
