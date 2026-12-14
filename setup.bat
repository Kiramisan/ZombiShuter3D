@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PYVER="
for /f "delims=" %%i in ('python -c "import sys; print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYVER=%%i"

set "VEROK="
if defined PYVER if not %PYVER% LSS 309 if not %PYVER% GTR 313 set "VEROK=1"

if not defined VEROK (
    echo Подходящий Python не найден. Автоматическая установка Python 3.12...
    winget install --id Python.Python.3.12 -e --scope user --silent --accept-source-agreements --accept-package-agreements
    if errorlevel 1 goto winget_fail
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"
    if exist "C:\Program Files\Python312\python.exe" set "PATH=C:\Program Files\Python312;C:\Program Files\Python312\Scripts;%PATH%"
    set "PYVER="
    for /f "delims=" %%i in ('python -c "import sys; print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYVER=%%i"
    if not defined PYVER goto not_found_after_install
)

echo Найден Python %PYVER%.
echo [1/3] Создние виртуального окружения...
python -m venv venv
if errorlevel 1 (
    echo [ОШИБКА] Не удалось создать окружение.
    pause
    exit /b 1
)
echo [2/3] Обновление pip...
venv\Scripts\python.exe -m pip install --upgrade pip
echo [3/3] Устанавливаю зависимости (panda3d==1.10.16)...
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ОШИБКА] Не удалось установить panda3d.
    pause
    exit /b 1
)
echo.
echo Готово! Игру можно запустить.
if /i not "%~1"=="nopause" pause
exit /b 0

:winget_fail
echo.
echo [ОШИБКА] Python не установлен.
echo Установите Python 3.12 вручную с https://www.python.org/downloads/
echo и отметьте "Add python.exe to PATH", затем запустите setup.bat снова.
pause
exit /b 1

:not_found_after_install
echo.
echo [ОШИБКА] Python 3.12 установился, но не найден по стандартному пути.
echo Запустите setup.bat ещё раз или установите Python вручную.
pause
exit /b 1
