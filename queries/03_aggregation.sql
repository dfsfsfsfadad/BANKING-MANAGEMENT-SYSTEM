-- 1. Валюта бойынша орташа баланс (валюталарды араластырмаймыз)
SELECT u.code,COUNT(*) AS account_count,ROUND(AVG(a.balance),2) AS avg_balance FROM accounts a JOIN currencies u ON u.currency_id=a.currency_id GROUP BY u.code ORDER BY u.code;
-- 2. Транзакциялар саны мен көлемі, валюта бойынша
SELECT u.code,COUNT(*) AS transaction_count,ROUND(SUM(t.amount),2) AS total_amount FROM transactions t JOIN accounts a ON a.account_id=t.account_id JOIN currencies u ON u.currency_id=a.currency_id GROUP BY u.code ORDER BY u.code;
-- 3. Клиенттер саны филиал бойынша
SELECT b.name,COUNT(c.client_id) AS client_count FROM branches b LEFT JOIN clients c ON c.branch_id=b.branch_id GROUP BY b.branch_id ORDER BY client_count DESC;
