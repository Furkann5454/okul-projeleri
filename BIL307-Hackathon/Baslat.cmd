@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Sanal ortam bulunamadi. EKIP.md dosyasindaki kurulum adimlarini izleyin.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m notebook notebook.ipynb
if errorlevel 1 pause
