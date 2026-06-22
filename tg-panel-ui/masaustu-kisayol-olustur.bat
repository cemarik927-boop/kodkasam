@echo off
set "PANEL_DIR=%~dp0"
set "TARGET=%PANEL_DIR%uygulama-olarak-ac.bat"
set "SHORTCUT=%USERPROFILE%\Desktop\Kodkasam Panel.lnk"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$shell=New-Object -ComObject WScript.Shell; $shortcut=$shell.CreateShortcut('%SHORTCUT%'); $shortcut.TargetPath='%TARGET%'; $shortcut.WorkingDirectory='%PANEL_DIR%'; $shortcut.IconLocation='%SystemRoot%\System32\shell32.dll,220'; $shortcut.Description='Kodkasam Telegram Y?netim Paneli'; $shortcut.Save()"
echo Masaustu kisayolu olusturuldu: Kodkasam Panel
pause
