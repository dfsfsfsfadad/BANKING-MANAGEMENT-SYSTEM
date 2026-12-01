-- Связи JOIN. Только читающие SELECT-запросы.
 -- ЗАДАЧА 25. Сложность 5/10. Показать клиентов, их счета и валюты

SELECT c.full_name,
       a.iban,
       a.balance,
       cur.code AS currency
FROM clients c
INNER JOIN accounts a ON c.client_id = a.client_id
INNER JOIN currencies cur ON a.currency_id = cur.currency_id;

-- Разбор: FROM берёт клиентов. INNER JOIN оставляет совпадающие записи; ON задаёт связь по ключу. Второй JOIN получает код валюты. SELECT формирует итоговые столбцы.
 -- ЗАДАЧА 26. Сложность 6/10. Количество счетов каждого типа, включая неиспользуемые типы

SELECT t.name,
       COUNT(a.account_id) AS account_count
FROM account_types t
LEFT JOIN accounts a ON t.account_type_id = a.account_type_id
GROUP BY t.account_type_id,
         t.name
ORDER BY account_count DESC;

-- Разбор: LEFT JOIN сохраняет все типы. COUNT(a.account_id) не считает NULL, поэтому тип без счетов получает 0. Группируем по ID и имени типа.
 -- ЗАДАЧА 27. Сложность 6/10. Клиенты без банковских счетов

SELECT c.client_id,
       c.full_name
FROM clients c
LEFT JOIN accounts a ON c.client_id = a.client_id
WHERE a.account_id IS NULL;

-- Разбор: LEFT JOIN сохраняет клиента без счета; столбцы счета тогда NULL. IS NULL отбирает только таких клиентов.
 -- ЗАДАЧА 28. Сложность 6/10. Показать сотрудников и филиалы

SELECT e.full_name,
       e.position,
       b.name AS branch_name
FROM employees e
JOIN branches b ON e.branch_id = b.branch_id
ORDER BY b.name,
         e.employee_id;

-- Разбор: JOIN по FK branch_id присоединяет название филиала; AS переименовывает столбец.
 -- ЗАДАЧА 29. Сложность 6/10. Показать владельцев карт

SELECT c.full_name,
       k.last4,
       k.card_type
FROM cards k
JOIN accounts a ON k.account_id = a.account_id
JOIN clients c ON a.client_id = c.client_id
ORDER BY k.card_id;

-- Разбор: Два JOIN проходят путь карта → счёт → клиент.
 -- ЗАДАЧА 30. Сложность 6/10. Показать кредиты с именами клиентов

SELECT l.loan_id,
       c.full_name,
       l.principal,
       l.status
FROM loans l
JOIN clients c ON l.client_id = c.client_id
ORDER BY l.loan_id;

-- Разбор: ON сопоставляет внешний ключ кредита с первичным ключом клиента.
 -- ЗАДАЧА 31. Сложность 7/10. Показать обращения и назначенных сотрудников

SELECT t.ticket_id,
       t.subject,
       e.full_name AS employee
FROM support_tickets t
LEFT JOIN employees e ON t.assigned_employee_id = e.employee_id
ORDER BY t.ticket_id;

-- Разбор: LEFT JOIN сохраняет обращения, даже если сотрудник не назначен.
 -- ЗАДАЧА 32. Сложность 7/10. Показать регулярные платежи и получателей

SELECT s.standing_order_id,
       b.recipient_name,
       s.amount,
       cur.code,
       s.frequency
FROM standing_orders s
JOIN transfer_beneficiaries b ON s.beneficiary_id = b.beneficiary_id
JOIN accounts a ON s.from_account_id = a.account_id
JOIN currencies cur ON a.currency_id = cur.currency_id
ORDER BY s.standing_order_id;

-- Разбор: JOIN связывает получателя, счёт списания и валюту по внешним ключам.
