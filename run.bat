@echo off
echo ========================================
echo Запуск телеграм-бота магазина масел
echo ========================================

echo.
echo Активация виртуального окружения...
call .\.venv\Scripts\activate.bat

echo.
echo Запуск бота...
python -m app.bot

pause
