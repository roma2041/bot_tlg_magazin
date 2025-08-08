-- Настройка MySQL базы данных для телеграм-бота магазина масел

-- Создание базы данных
CREATE DATABASE IF NOT EXISTS oil_shop 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Использование базы данных
USE oil_shop;

-- Создание пользователя (опционально, для безопасности)
-- CREATE USER 'oil_bot'@'localhost' IDENTIFIED BY 'your_secure_password';
-- GRANT ALL PRIVILEGES ON oil_shop.* TO 'oil_bot'@'localhost';
-- FLUSH PRIVILEGES;

-- Проверка создания базы
SHOW DATABASES LIKE 'oil_shop';

-- Инструкции:
-- 1. Запустите этот скрипт в MySQL Workbench или командной строке MySQL
-- 2. Если создаете пользователя, обновите .env файл с новыми данными
-- 3. Таблицы создадутся автоматически при первом запуске бота
