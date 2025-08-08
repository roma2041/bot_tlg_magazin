@echo off
echo ========================================
echo Установка телеграм-бота магазина масел
echo ========================================

echo.
echo 1. Создание виртуального окружения...
python -m venv .venv

echo.
echo 2. Активация виртуального окружения...
call .\.venv\Scripts\activate.bat

echo.
echo 3. Установка зависимостей...
pip install -r requirements.txt

echo.
echo 4. Создание файла конфигурации...
if not exist .env (
    copy env_example.txt .env
    echo Файл .env создан. Отредактируйте его перед запуском!
) else (
    echo Файл .env уже существует.
)

echo.
echo ========================================
echo Установка завершена!
echo ========================================
echo.
echo Следующие шаги:
echo 1. Установите MySQL Server
echo 2. Создайте базу данных: CREATE DATABASE oil_shop;
echo 3. Отредактируйте файл .env
echo 4. Запустите бота: python -m app.bot
echo.
pause
