-- Бизнес-аналитика. Только читающие SELECT-запросы.
 -- ЗАДАЧА 41. Сложность 9/10. Пять крупнейших клиентов по общему балансу в тенге

SELECT c.client_id,
       c.full_name,
       SUM(a.balance) AS total_balance
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE cur.code = 'KZT'
GROUP BY c.client_id,
         c.full_name
ORDER BY total_balance DESC,
         c.client_id
LIMIT 5;

-- Разбор: WHERE оставляет тенге. SUM складывает балансы каждого клиента. ORDER BY сортирует суммы, ID разрешает равенства. LIMIT ограничивает результат пятью строками.
 -- ЗАДАЧА 42. Сложность 9/10. Статистика завершенных платежей в тенге по месяцам

SELECT DATE_TRUNC('month', p.paid_at::timestamp) AS MONTH,
       COUNT(*) AS payment_count,
       SUM(p.amount) AS total_amount
FROM payments p
JOIN accounts a ON p.account_id = a.account_id
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE p.status = 'COMPLETED'
    AND cur.code = 'KZT'
GROUP BY DATE_TRUNC('month', p.paid_at::timestamp)
ORDER BY MONTH;

-- Разбор: paid_at хранится как TEXT, поэтому ::timestamp преобразует его в дату-время. DATE_TRUNC выделяет начало месяца. COUNT и SUM считают завершенные платежи. Предполагаются корректные даты.
 -- ЗАДАЧА 43. Сложность 9/10. Банкоматы: число операций и процент успешных

SELECT t.terminal_code,
       COUNT(o.operation_id) AS operation_count,
       COUNT(o.operation_id) FILTER (
                                     WHERE o.status = 'SUCCESS') AS success_count,
       ROUND(100.0 * COUNT(o.operation_id) FILTER (
                                                   WHERE o.status = 'SUCCESS') / NULLIF(COUNT(o.operation_id), 0), 2) AS success_percent
FROM atms t
LEFT JOIN atm_operations o ON t.atm_id = o.atm_id
GROUP BY t.atm_id,
         t.terminal_code
ORDER BY operation_count DESC;

-- Разбор: FILTER задаёт условие для отдельной агрегатной функции. NULLIF превращает нулевой знаменатель в NULL, предотвращая деление на ноль. Процент при отсутствии операций не определён.
 -- ЗАДАЧА 44. Сложность 9/10. Кредитные графики: сумма неоплаченных взносов

SELECT l.loan_id,
       c.full_name,
       cur.code,
       COUNT(i.installment_id) FILTER (
                                       WHERE i.status <> 'PAID') AS unpaid_count,
       COALESCE(SUM(i.principal_due + i.interest_due) FILTER (
                                                              WHERE i.status <> 'PAID'), 0) AS scheduled_unpaid
FROM loans l
JOIN clients c ON l.client_id = c.client_id
JOIN currencies cur ON l.currency_id = cur.currency_id
LEFT JOIN loan_installments i ON l.loan_id = i.loan_id
GROUP BY l.loan_id,
         c.full_name,
         cur.code
ORDER BY cur.code,
         scheduled_unpaid DESC;

-- Разбор: LEFT JOIN сохраняет кредиты без графика. FILTER исключает оплаченные взносы. SUM складывает основной долг и проценты по графику. COALESCE заменяет NULL на 0. Это сумма по учебному графику, не фактический остаток долга.
 -- ЗАДАЧА 45. Сложность 9/10. Рейтинг клиентов по балансу отдельно для каждой валюты

SELECT c.client_id,
       c.full_name,
       cur.code AS currency,
       SUM(a.balance) AS total_balance,
       DENSE_RANK() OVER (PARTITION BY cur.code
                          ORDER BY SUM(a.balance) DESC) AS client_rank
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
JOIN currencies cur ON a.currency_id = cur.currency_id
GROUP BY c.client_id,
         c.full_name,
         cur.code
ORDER BY currency,
         client_rank,
         c.client_id;

-- Разбор: GROUP BY вычисляет общий баланс клиента в валюте. OVER описывает окно; PARTITION BY начинает рейтинг заново для каждой валюты. DENSE_RANK даёт одинаковое место одинаковым суммам без пропусков мест.
 -- ЗАДАЧА 46. Сложность 10/10. Филиалы: количество клиентов, счетов и баланс в тенге

SELECT b.name,
       b.city,

    (SELECT COUNT(*)
     FROM clients c
     WHERE c.branch_id = b.branch_id) AS client_count,

    (SELECT COUNT(*)
     FROM accounts a
     WHERE a.branch_id = b.branch_id) AS account_count,

    (SELECT COALESCE(SUM(a.balance), 0)
     FROM accounts a
     JOIN currencies cur ON a.currency_id = cur.currency_id
     WHERE a.branch_id = b.branch_id
         AND cur.code = 'KZT') AS kzt_balance
FROM branches b
ORDER BY kzt_balance DESC;

-- Разбор: Три независимых подзапроса считают клиентов по филиалу регистрации, счета по филиалу обслуживания и баланс только в тенге. Так не возникает лишнего умножения строк при JOIN нескольких таблиц.
 -- ЗАДАЧА 47. Сложность 10/10. Доля каждого клиента в общем балансе своей валюты

SELECT c.client_id,
       c.full_name,
       cur.code AS currency,
       SUM(a.balance) AS total_balance,
       ROUND(100.0 * SUM(a.balance) / NULLIF(SUM(SUM(a.balance)) OVER (PARTITION BY cur.code), 0), 2) AS balance_percent
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
JOIN currencies cur ON a.currency_id = cur.currency_id
GROUP BY c.client_id,
         c.full_name,
         cur.code
ORDER BY currency,
         balance_percent DESC NULLS LAST,
         c.client_id;

-- Разбор: Внутренний SUM считает баланс клиента. Внешний SUM(...) OVER складывает итоги всех клиентов данной валюты, не объединяя их строки. Делим баланс клиента на общий и умножаем на 100. NULLS LAST ставит неопределённые проценты в конец.
 -- ЗАДАЧА 48. Сложность 10/10. Рейтинг филиалов по числу зарегистрированных клиентов

SELECT b.name,
       COUNT(c.client_id) AS client_count,
       DENSE_RANK() OVER (
                          ORDER BY COUNT(c.client_id) DESC) AS branch_rank
FROM branches b
LEFT JOIN clients c ON b.branch_id = c.branch_id
GROUP BY b.branch_id,
         b.name
ORDER BY branch_rank,
         b.name;

-- Разбор: LEFT JOIN сохраняет филиалы без клиентов; DENSE_RANK присваивает место итогам COUNT.
 -- ЗАДАЧА 49. Сложность 10/10. Доля завершённых переводов по каждой валюте

SELECT cur.code,
       COUNT(*) AS transfer_count,
       ROUND(100.0 * COUNT(*) FILTER (
                                      WHERE t.status = 'COMPLETED') / NULLIF(COUNT(*), 0), 2) AS completed_percent
FROM transfers t
JOIN currencies cur ON t.currency_id = cur.currency_id
GROUP BY cur.code
ORDER BY cur.code;

-- Разбор: FILTER считает только завершённые переводы; NULLIF защищает от деления на ноль.
 -- ЗАДАЧА 50. Сложность 10/10. Топ-5 категорий завершённых платежей в тенге

SELECT p.category,
       COUNT(*) AS payment_count,
       SUM(p.amount) AS total_amount
FROM payments p
JOIN accounts a ON p.account_id = a.account_id
JOIN currencies cur ON a.currency_id = cur.currency_id
WHERE p.status = 'COMPLETED'
    AND cur.code = 'KZT'
GROUP BY p.category
ORDER BY total_amount DESC,
         p.category
LIMIT 5;

-- Разбор: WHERE оставляет завершённые KZT-платежи; GROUP BY группирует категории; LIMIT выбирает пять крупнейших.
