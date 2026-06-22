@echo off
set "TASK_NAME=TG Kodkasam Panel"
schtasks /Delete /TN "%TASK_NAME%" /F
echo Otomatik baslatma gorevi kaldirildi.
pause
