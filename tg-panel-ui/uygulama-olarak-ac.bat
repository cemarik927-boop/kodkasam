@echo off
setlocal
set "PYTHON_EXE=C:\Users\mecme\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
set "PANEL_DIR=%~dp0"
set "PANEL_URL=http://127.0.0.1:4180/"

cscript //nologo "%PANEL_DIR%sunucu-gizli-baslat.vbs" "%PYTHON_EXE%" "%PANEL_DIR%server.py" >nul 2>nul

powershell -NoProfile -ExecutionPolicy Bypass -Command "$url='%PANEL_URL%'; for($i=0;$i -lt 20;$i++){ try { Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1 | Out-Null; exit 0 } catch { Start-Sleep -Milliseconds 500 } }; exit 1" >nul 2>nul

set "BROWSER="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "BROWSER=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not defined BROWSER if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "BROWSER=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined BROWSER if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "BROWSER=%LocalAppData%\Google\Chrome\Application\chrome.exe"
if not defined BROWSER if exist "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" set "BROWSER=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not defined BROWSER if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" set "BROWSER=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"

if defined BROWSER (
  start "Kodkasam Panel" "%BROWSER%" --app="%PANEL_URL%" --window-size=1280,820 --user-data-dir="%LocalAppData%\KodkasamPanelApp"
) else (
  start "" "%PANEL_URL%"
)
endlocal
