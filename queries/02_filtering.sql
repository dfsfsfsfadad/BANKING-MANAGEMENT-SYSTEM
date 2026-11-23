-- 1. Алматыдағы клиенттер
SELECT c.client_id,c.full_name,b.name FROM clients c JOIN branches b ON b.branch_id=c.branch_id WHERE b.city='Almaty' ORDER BY c.client_id;
-- 2. Үлкен KZT шоттары
SELECT a.account_id,c.full_name,a.balance FROM accounts a JOIN clients c ON c.client_id=a.client_id JOIN currencies u ON u.currency_id=a.currency_id WHERE u.code='KZT' AND a.balance>=500000 ORDER BY a.balance DESC;
-- 3. 2026 жылғы қазан транзакциялары
SELECT transaction_id,account_id,amount,occurred_at FROM transactions WHERE occurred_at>='2026-10-01' AND occurred_at<'2026-11-01' ORDER BY occurred_at;
