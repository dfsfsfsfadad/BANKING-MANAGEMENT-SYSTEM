-- Агрегирование. Только читающие SELECT-запросы.
 -- ЗАДАЧА 17. Сложность 4/10. Посчитать клиентов по филиалам

SELECT branch_id,
       COUNT(*) AS client_count
FROM clients
GROUP BY branch_id
ORDER BY client_count DESC;

-- Разбор: GROUP BY объединяет строки с одинаковым branch_id. COUNT(*) считает строки каждой группы. AS задаёт название вычисленного столбца.
 -- ЗАДАЧА 18. Сложность 4/10. Средний, минимальный и максимальный баланс по валютам

SELECT cur.code,
       ROUND(AVG(a.balance), 2) AS avg_balance,
       MIN(a.balance) AS min_balance,
       MAX(a.balance) AS max_balance
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
GROUP BY cur.code
ORDER BY cur.code;

-- Разбор: AVG вычисляет среднее, ROUND округляет до двух знаков, MIN и MAX находят крайние значения. GROUP BY отделяет валюты, чтобы не смешивать разные денежные единицы.
 -- ЗАДАЧА 19. Сложность 4/10. Клиенты с несколькими счетами

SELECT c.client_id,
       c.full_name,
       COUNT(a.account_id) AS account_count
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
GROUP BY c.client_id,
         c.full_name
HAVING COUNT(a.account_id) > 1
ORDER BY account_count DESC;

-- Разбор: JOIN связывает клиента со счетами. GROUP BY формирует группу каждого клиента. HAVING проверяет количество уже после группировки. ID предотвращает объединение однофамильцев.
 -- ЗАДАЧА 20. Сложность 4/10. Подсчитать клиентов

SELECT COUNT(*) AS client_count
FROM clients;

-- Разбор: COUNT(*) считает строки; AS задаёт понятное имя результата.
 -- ЗАДАЧА 21. Сложность 5/10. Посчитать операции по направлениям банкоматов

SELECT operation_type,
       COUNT(*) AS operation_count
FROM atm_operations
GROUP BY operation_type
ORDER BY operation_count DESC,
         operation_type;

-- Разбор: GROUP BY собирает одинаковые типы; COUNT считает записи.
 -- ЗАДАЧА 22. Сложность 5/10. Посчитать карты по статусам

SELECT status,
       COUNT(*) AS card_count
FROM cards
GROUP BY status
ORDER BY status;

-- Разбор: GROUP BY создаёт группу каждого статуса.
 -- ЗАДАЧА 23. Сложность 5/10. Подсчитать объём кредитов по валютам

SELECT cur.code,
       COUNT(*) AS loan_count,
       SUM(l.principal) AS principal_total
FROM loans l
JOIN currencies cur ON l.currency_id = cur.currency_id
GROUP BY cur.code
ORDER BY cur.code;

-- Разбор: SUM складывает номинальные суммы кредитов внутри одной валюты; не остаток долга.
 -- ЗАДАЧА 24. Сложность 5/10. Подсчитать операции с ошибками по банкоматам

SELECT atm_id,
       COUNT(*) AS error_count
FROM atm_operations
WHERE status = 'ERROR'
GROUP BY atm_id
HAVING COUNT(*) >= 10
ORDER BY error_count DESC,
         atm_id;

-- Разбор: WHERE фильтрует записи до группировки; HAVING проверяет итог группы.
