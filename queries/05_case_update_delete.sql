-- Имя файла сохранено по образцу архитектуры. Для практики используются только SELECT, CASE и подзапросы; UPDATE и DELETE отсутствуют.
-- CASE и подзапросы. Только читающие SELECT-запросы.
 -- ЗАДАЧА 33. Сложность 7/10. Разделить счета в тенге на категории баланса

SELECT a.iban,
       a.balance,
       CASE
           WHEN a.balance >= 500000 THEN 'Large'
           WHEN a.balance >= 100000 THEN 'Medium'
           ELSE 'Small'
       END AS balance_category
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE cur.code = 'KZT'
ORDER BY a.balance DESC;

-- Разбор: CASE проверяет WHEN сверху вниз и возвращает первое подходящее THEN. ELSE — остальные значения. END завершает выражение. WHERE ограничивает валюту.
 -- ЗАДАЧА 34. Сложность 7/10. Показать клиентов без кредитов

SELECT c.client_id,
       c.full_name
FROM clients c
WHERE NOT EXISTS
        (SELECT 1
         FROM loans l
         WHERE l.client_id = c.client_id);

-- Разбор: Вложенный SELECT ищет кредит текущего клиента. SELECT 1 — условная константа: важен факт наличия строки. NOT EXISTS истинно, если совпадений нет.
 -- ЗАДАЧА 35. Сложность 7/10. Счета выше среднего баланса своей валюты

SELECT a.iban,
       a.balance,
       cur.code
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE a.balance >
        (SELECT AVG(a2.balance)
         FROM accounts a2
         WHERE a2.currency_id = a.currency_id)
ORDER BY cur.code,
         a.balance DESC;

-- Разбор: a2 — второй псевдоним той же таблицы. Подзапрос логически рассчитывает среднее по валюте текущего счета. Внешний WHERE сравнивает баланс с этим средним.
 -- ЗАДАЧА 36. Сложность 8/10. Разделить кредиты по статусу просрочки

SELECT loan_id,
       status,
       CASE
           WHEN status = 'OVERDUE' THEN 'Overdue'
           WHEN status = 'CLOSED' THEN 'Closed'
           ELSE 'Current'
       END AS loan_category
FROM loans
ORDER BY loan_id;

-- Разбор: CASE проверяет WHEN сверху вниз; ELSE обрабатывает остальные статусы.
 -- ЗАДАЧА 37. Сложность 8/10. Найти клиентов с активными кредитами

SELECT c.client_id,
       c.full_name
FROM clients c
WHERE EXISTS
        (SELECT 1
         FROM loans l
         WHERE l.client_id = c.client_id
             AND l.status = 'ACTIVE')
ORDER BY c.client_id;

-- Разбор: EXISTS истинно, если подзапрос находит хотя бы одну строку.
 -- ЗАДАЧА 38. Сложность 8/10. Найти банкоматы с числом операций выше среднего

SELECT atm_id,
       COUNT(*) AS operation_count
FROM atm_operations
GROUP BY atm_id
HAVING COUNT(*) >
    (SELECT AVG(n)
     FROM
         (SELECT COUNT(*) AS n
          FROM atm_operations
          GROUP BY atm_id) x)
ORDER BY operation_count DESC,
         atm_id;

-- Разбор: Вложенная группировка вычисляет количество по банкоматам; AVG находит среднее; HAVING сравнивает группы.
 -- ЗАДАЧА 39. Сложность 8/10. Объединить события заявок и кредитов

SELECT client_id,
       'Application' AS event_type,
       status
FROM loan_applications
UNION ALL
SELECT client_id,
       'Loan' AS event_type,
       status
FROM loans
ORDER BY client_id,
         event_type,
         status;

-- Разбор: UNION ALL объединяет строки двух запросов одинаковой структуры, не удаляя дубликаты.
 -- ЗАДАЧА 40. Сложность 8/10. Показать счёт с максимальным балансом в тенге

SELECT a.account_id,
       a.balance
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE cur.code = 'KZT'
    AND a.balance =
        (SELECT MAX(a2.balance)
         FROM accounts a2
         JOIN currencies cu ON a2.currency_id = cu.currency_id
         WHERE cu.code = 'KZT')
ORDER BY a.account_id;

-- Разбор: Подзапрос вычисляет максимум в тенге; внешний SELECT сохраняет все счета с таким балансом.
