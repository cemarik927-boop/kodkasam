@echo off
setlocal
cd /d "%~dp0tg-panel-ui"

set "PANEL_HOST=0.0.0.0"
set "PANEL_PORT=4180"

echo KodKasam sunucusu baslatiliyor...
echo Hata olursa bu pencere kapanmayacak.
echo.

where py >nul 2>nul
if %errorlevel%==0 (
  py server.py
  echo.
  echo Sunucu kapandi veya hata verdi.
  pause
  exit /b
)

where python >nul 2>nul
if %errorlevel%==0 (
  python server.py
  echo.
  echo Sunucu kapandi veya hata verdi.
  pause
  exit /b
)

echo Python bulunamadi.
echo Once Python 3 kurmalisin: https://www.python.org/downloads/windows/
echo Kurulumda "Add python.exe to PATH" secenegini isaretle.
pause
