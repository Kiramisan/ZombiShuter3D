@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "GAMEPY="
if exist venv\Scripts\python.exe set "GAMEPY=venv\Scripts\python.exe"
if not defined GAMEPY if exist src\venv\Scripts\python.exe set "GAMEPY=src\venv\Scripts\python.exe"

if not defined GAMEPY (
    echo Окружение не найдено - запускаю автоматическую установку...
    call setup.bat nopause
    if exist venv\Scripts\python.exe set "GAMEPY=venv\Scripts\python.exe"
)

if not defined GAMEPY (
    echo.
    echo [ОШИБКА] Не удалось подготовить окружение. Запустите setup.bat вручную.
    pause
    exit /b 1
)

%GAMEPY% src\main.py
