@echo off
set "TASK_NAME=TG Kodkasam Panel"
set "PANEL_DIR=%~dp0"
schtasks /Create /TN "%TASK_NAME%" /TR "\"%PANEL_DIR%sunucu-acik-kalsin.bat\"" /SC ONLOGON /RL LIMITED /F
echo.
echo Otomatik baslatma gorevi kuruldu: %TASK_NAME%
echo Bilgisayar acilip kullanici oturum actiginda panel sunucusu baslar.
pause
