## Телеграм‑бот магазина моторных масел (MySQL)

Полнофункциональный Telegram‑бот для продажи моторных масел: каталог, корзина, оформление заказов, оплата при получении, админ‑панель. Хранение данных в MySQL (async SQLAlchemy + aiomysql).

### Основные возможности
- **Каталог**: категории, карточки товаров (описание, фото, цена, наличие)
- **Корзина**: добавление/уменьшение/удаление, итоговая сумма
- **Оформление**: телефон, способ доставки (самовывоз/курьер), адрес
- **Оплата**: 
  - Оплата при получении (нал/перевод)
  - Telegram Invoices (опционально)
- **Заказы**: создание, статусы, уведомления об оплате
- **Админ‑панель**: `/admin` — добавление категорий и товаров, просмотр заказов
- **Демо‑данные**: автосоздание 2 категорий и 2 товаров при первом запуске

### Технологии
- **Python** 3.11+
- **aiogram** 3.7+
- **SQLAlchemy** 2.x (async)
- **MySQL** 8.0+ (драйвер: aiomysql)
- **Pydantic Settings** для конфигурации через `.env`

## Требования
- Установленный Python 3.11+
- MySQL Server 8.0+
- Токен бота от BotFather

## Установка и запуск (Windows)
1) Клонируйте/распакуйте проект в `C:\Users\Lenovo\Desktop\bot_answfer`
2) Создайте виртуальное окружение и установите зависимости:
```powershell
# Если PowerShell блокирует скрипты, разрешите на текущую сессию (опционально):
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

python -m venv .venv
# Можно не активировать окружение и использовать python -m pip
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
3) Создайте базу данных MySQL:
```sql
CREATE DATABASE oil_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
Или выполните скрипт `mysql_setup.sql` в MySQL Workbench.

4) Создайте `.env` из примера и заполните:
```powershell
copy env_example.txt .env
notepad .env
```
Пример значений:
```env
BOT_TOKEN=123456:ABC-Your-Bot-Token
ADMIN_IDS=7010480336        

DB_HOST=localhost
DB_PORT=3306
DB_USER=user1
DB_PASSWORD=123456789
DB_NAME=oil_shop

PAYMENTS_ENABLED=false
PAYMENT_PROVIDER_TOKEN=
CURRENCY=RUB
SHOP_TITLE=Моторные масла
```
Важно: `ADMIN_IDS` — строка со списком ID через запятую, но разрешается указать и один ID (будет распознан корректно).

5) Запуск бота:
```powershell
# Вариант 1 (рекомендуется)
python main.py

# Вариант 2
python -m app.bot
```

## Использование
- Откройте бота в Telegram и отправьте `/start`
- Для входа в админ‑панель — `/admin` (только для ID из `ADMIN_IDS`)
- В админ‑панели доступны: список категорий/товаров/заказов, добавление категории, мастера добавления товара

## Переменные окружения
- **BOT_TOKEN**: токен Telegram‑бота (обязательно)
- **ADMIN_IDS**: список Telegram ID администраторов (через запятую или один ID)
- **DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME**: доступ к MySQL
- **PAYMENTS_ENABLED**: `true/false` — включить оплату через Telegram Invoices
- **PAYMENT_PROVIDER_TOKEN**: провайдер платежей для Telegram (если включено)
- **CURRENCY**: валюта (например, `RUB`)
- **SHOP_TITLE**: отображаемое название магазина

## Структура проекта
```
bot_answfer/
├── app/
│   ├── __init__.py
│   ├── bot.py              # Точка входа (модуль)
│   ├── config.py           # Конфигурация (.env, MySQL URL)
│   ├── database.py         # Инициализация async‑движка MySQL
│   ├── models.py           # SQLAlchemy модели
│   ├── services.py         # Бизнес‑логика (каталог/корзина/заказы)
│   ├── keyboards.py        # Клавиатуры aiogram
│   ├── handlers_user.py    # Пользовательские хендлеры
│   └── handlers_admin.py   # Админ‑хендлеры
├── main.py                 # Альтернативная точка входа (python main.py)
├── requirements.txt        # Зависимости
├── env_example.txt         # Пример .env
├── mysql_setup.sql         # Создание БД
├── QUICK_START.md          # Краткий старт
├── STARTUP_GUIDE.md        # Пошаговое руководство
└── FINAL_STATUS.md         # Финальная памятка
```

## Частые проблемы и решения
- **ADMIN_IDS: ValidationError (ожидается список)**
  - Укажите `ADMIN_IDS` как строку со значениями через запятую, либо одним числом: `ADMIN_IDS=7010480336`
- **aiogram 3.7+ — parse_mode**
  - В 3.7 удалён параметр `parse_mode` в конструкторе `Bot`. В проекте использован поддерживаемый подход.
- **PowerShell блокирует активацию venv**
  - Используйте `python -m pip ...` без активации окружения или выполните: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- **Нет подключения к MySQL**
  - Проверьте, что сервер запущен, логин/пароль корректны, база `oil_shop` создана, порт 3306 открыт

## Планы для расширения
- Промокоды/скидки
- Стоимость и зоны доставки
- Веб‑панель администратора
- Интеграции с платёжными провайдерами (ЮKassa/Stripe)
- Экспорт заказов (CSV/Excel/1С)

---
Готово к работе. При первом запуске будут созданы таблицы и добавлены демо‑данные. Удачных продаж! 🚀
