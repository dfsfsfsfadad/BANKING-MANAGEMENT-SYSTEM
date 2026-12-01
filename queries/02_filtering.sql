-- Фильтрация. Только читающие SELECT-запросы.
 -- ЗАДАЧА 09. Сложность 2/10. Найти активные счета в тенге с балансом выше 100000

SELECT a.account_id,
       a.iban,
       a.balance
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE a.status = 'ACTIVE'
    AND cur.code = 'KZT'
    AND a.balance > 100000
ORDER BY a.balance DESC;

-- Разбор: a и cur — псевдонимы таблиц. JOIN связывает валюту по currency_id. WHERE оставляет подходящие строки; AND требует выполнения всех условий. DESC сортирует от большего к меньшему.
 -- ЗАДАЧА 10. Сложность 2/10. Найти филиалы в Алматы или Астане

SELECT name,
       city
FROM branches
WHERE city IN ('Almaty',
               'Astana');

-- Разбор: IN проверяет принадлежность значения списку. SELECT выводит название и город.
 -- ЗАДАЧА 11. Сложность 3/10. Найти счета в диапазоне 100000–500000 тенге

SELECT a.iban,
       a.balance
FROM accounts a
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE cur.code = 'KZT'
    AND a.balance BETWEEN 100000 AND 500000
ORDER BY a.balance;

-- Разбор: BETWEEN включает обе границы диапазона. ORDER BY без DESC сортирует по возрастанию.
 -- ЗАДАЧА 12. Сложность 3/10. Найти карты с заблокированным статусом

SELECT card_id,
       account_id,
       last4
FROM cards
WHERE status = 'BLOCKED'
ORDER BY card_id;

-- Разбор: WHERE отбирает заблокированные карты; last4 — последние 4 символа учебной карты.
 -- ЗАДАЧА 13. Сложность 3/10. Найти клиентов по шаблону имени

SELECT client_id,
       full_name
FROM clients
WHERE full_name ILIKE 'demo client 01%'
ORDER BY client_id;

-- Разбор: ILIKE ищет без учёта регистра; % обозначает любое продолжение.
 -- ЗАДАЧА 14. Сложность 3/10. Найти открытые обращения высокого приоритета

SELECT ticket_id,
       subject,
       priority
FROM support_tickets
WHERE status = 'OPEN'
    AND priority = 'HIGH'
ORDER BY ticket_id;

-- Разбор: AND требует одновременно OPEN и HIGH.
 -- ЗАДАЧА 15. Сложность 3/10. Найти непрочитанные уведомления

SELECT notification_id,
       client_id,
       title
FROM customer_notifications
WHERE read_at IS NULL
ORDER BY notification_id;

-- Разбор: IS NULL проверяет отсутствие даты прочтения.
 -- ЗАДАЧА 16. Сложность 4/10. Найти незавершённые переводы

SELECT transfer_id,
       amount,
       status
FROM transfers
WHERE status IN ('FAILED',
                 'PENDING')
ORDER BY transfer_id;

-- Разбор: IN проверяет список статусов; PENDING означает ожидание, а не отказ.
