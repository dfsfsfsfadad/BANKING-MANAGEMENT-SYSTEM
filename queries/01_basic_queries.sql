-- Основы SELECT. Только читающие SELECT-запросы.
 -- ЗАДАЧА 01. Сложность 1/10. Вывести список филиалов

SELECT branch_id,
       name,
       city,
       address
FROM branches
ORDER BY branch_id;

-- Разбор: FROM берёт таблицу филиалов. SELECT выбирает четыре столбца. ORDER BY сортирует по идентификатору.
 -- ЗАДАЧА 02. Сложность 1/10. Показать идентификаторы и имена первых 10 клиентов

SELECT client_id,
       full_name
FROM clients
ORDER BY client_id
LIMIT 10;

-- Разбор: SELECT выбирает столбцы; FROM задаёт таблицу; ORDER BY сортирует; LIMIT оставляет 10 строк.
 -- ЗАДАЧА 03. Сложность 1/10. Показать уникальные города

SELECT DISTINCT city
FROM branches
ORDER BY city;

-- Разбор: DISTINCT устраняет повторяющиеся города; ORDER BY сортирует.
 -- ЗАДАЧА 04. Сложность 1/10. Показать справочник валют

SELECT code,
       name,
       symbol
FROM currencies
ORDER BY code;

-- Разбор: SELECT выводит нужные поля; FROM выбирает справочник.
 -- ЗАДАЧА 05. Сложность 1/10. Посмотреть виды транзакций

SELECT name,
       direction
FROM transaction_types
ORDER BY name;

-- Разбор: direction обозначает направление операции; ORDER BY сортирует названия.
 -- ЗАДАЧА 06. Сложность 2/10. Показать 10 последних операций

SELECT transaction_id,
       amount,
       occurred_at
FROM transactions
ORDER BY occurred_at DESC,
         transaction_id DESC
LIMIT 10;

-- Разбор: DESC выводит поздние даты первыми; вторичный ключ сортировки разрешает равенства.
 -- ЗАДАЧА 07. Сложность 2/10. Показать статусы банковских карт

SELECT DISTINCT status
FROM cards
ORDER BY status;

-- Разбор: DISTINCT выводит каждое значение статуса один раз.
 -- ЗАДАЧА 08. Сложность 2/10. Показать должности сотрудников

SELECT DISTINCT POSITION
FROM employees
ORDER BY POSITION;

-- Разбор: DISTINCT устраняет повторяющиеся должности.
