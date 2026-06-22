@echo off
cd /d "%~dp0"
set "PANEL_HOST=0.0.0.0"
set "PANEL_PORT=4180"
echo KodKasam paneli baslatiliyor...
echo Hata olursa bu pencere kapanmayacak.
echo.

where py >nul 2>nul
if %errorlevel%==0 (
  start "" "http://127.0.0.1:4180/"
  py server.py
  echo.
  echo Sunucu kapandi veya hata verdi.
  pause
  exit /b
)

where python >nul 2>nul
if %errorlevel%==0 (
  start "" "http://127.0.0.1:4180/"
  python server.py
  echo.
  echo Sunucu kapandi veya hata verdi.
  pause
  exit /b
)

echo Python bulunamadi. Python 3 kur ve Add to PATH sec.
pause
