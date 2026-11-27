-- 1. Клиент, шот, филиал, валюта
SELECT c.full_name,b.name AS branch,u.code,a.iban,a.balance FROM accounts a JOIN clients c ON c.client_id=a.client_id JOIN branches b ON b.branch_id=a.branch_id JOIN currencies u ON u.currency_id=a.currency_id ORDER BY c.client_id LIMIT 30;
-- 2. P2P аударымдар
SELECT t.transfer_id,src.full_name AS sender,dst.full_name AS receiver,t.amount,u.code,t.status FROM transfers t JOIN accounts sa ON sa.account_id=t.from_account_id JOIN clients src ON src.client_id=sa.client_id JOIN accounts da ON da.account_id=t.to_account_id JOIN clients dst ON dst.client_id=da.client_id JOIN currencies u ON u.currency_id=t.currency_id ORDER BY t.transfer_id LIMIT 30;
-- 3. Несие төлемдері
SELECT l.loan_id,c.full_name,COUNT(lp.loan_payment_id) AS payments_count,COALESCE(SUM(lp.amount),0) AS paid_total FROM loans l JOIN clients c ON c.client_id=l.client_id LEFT JOIN loan_payments lp ON lp.loan_id=l.loan_id GROUP BY l.loan_id ORDER BY l.loan_id;
