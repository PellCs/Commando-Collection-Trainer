@echo off
cd /d "%~dp0"
py -m pip install --upgrade pyinstaller || goto :fail
py -m PyInstaller --onefile --noconsole --clean --icon icon.ico --name "CommandoTrainer" Commando_Collection_Trainer_v3.pyw || goto :fail
echo.
echo Done. Your exe is dist\CommandoTrainer.exe
pause
exit /b 0
:fail
echo Build failed. See the messages above.
pause
exit /b 1
