@echo off
set "PYTHON_EXE=C:\Users\mecme\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
set "PANEL_DIR=%~dp0"
set "PANEL_HOST=0.0.0.0"
set "PANEL_PORT=4180"
cd /d "%PANEL_DIR%"
"%PYTHON_EXE%" "%PANEL_DIR%server.py"
