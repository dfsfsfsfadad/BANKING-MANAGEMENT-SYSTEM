-- 1. Валюта бойынша орташа шот балансы
SELECT u.code,COUNT(*) AS accounts,ROUND(AVG(a.balance),2) AS average_balance FROM accounts a JOIN currencies u ON u.currency_id=a.currency_id GROUP BY u.code ORDER BY u.code;
-- 2. 2026-11-18 күніндегі мерзімі өткен, жабылмаған несиелер (snapshot)
SELECT l.loan_id,c.full_name,l.principal,l.due_date,l.status FROM loans l JOIN clients c ON c.client_id=l.client_id WHERE l.due_date<'2026-11-18' AND l.status<>'CLOSED' ORDER BY l.due_date;
-- 3. Айлық транзакция көлемі (валюта бойынша, қозғалыс саны; кіріс/шығыс бірге)
SELECT substr(t.occurred_at,1,7) AS month,u.code,COUNT(*) AS operations,ROUND(SUM(t.amount),2) AS gross_volume FROM transactions t JOIN accounts a ON a.account_id=t.account_id JOIN currencies u ON u.currency_id=a.currency_id GROUP BY month,u.code ORDER BY month,u.code;
-- 4. Филиал белсенділігі: шот саны және операция көлемі (KZT ғана)
SELECT b.name,COUNT(DISTINCT a.account_id) AS kzt_accounts,COUNT(t.transaction_id) AS transactions_count,ROUND(COALESCE(SUM(t.amount),0),2) AS kzt_volume FROM branches b LEFT JOIN accounts a ON a.branch_id=b.branch_id AND a.currency_id=(SELECT currency_id FROM currencies WHERE code='KZT') LEFT JOIN transactions t ON t.account_id=a.account_id GROUP BY b.branch_id ORDER BY kzt_volume DESC;
-- 5. Аяқталған P2P аударымдар, валюта бойынша
SELECT u.code,COUNT(*) AS completed_transfers,ROUND(SUM(t.amount),2) AS total_amount FROM transfers t JOIN currencies u ON u.currency_id=t.currency_id WHERE t.status='COMPLETED' GROUP BY u.code;
-- 6. Депозиттің қарапайым болжамды сыйақысы (күн/365; капиталдандырусыз)
SELECT d.deposit_id,c.full_name,u.code,d.principal,dt.annual_rate,ROUND(d.principal*dt.annual_rate/100.0*(julianday(d.maturity_date)-julianday(d.opened_at))/365.0,2) AS estimated_interest FROM deposits d JOIN clients c ON c.client_id=d.client_id JOIN accounts a ON a.account_id=d.account_id JOIN currencies u ON u.currency_id=a.currency_id JOIN deposit_types dt ON dt.deposit_type_id=d.deposit_type_id ORDER BY d.deposit_id;
-- 7. Клиенттердің несие бойынша төлемдері
SELECT l.loan_id,c.full_name,l.principal,COALESCE(SUM(lp.amount),0) AS paid_amount FROM loans l JOIN clients c ON c.client_id=l.client_id LEFT JOIN loan_payments lp ON lp.loan_id=l.loan_id GROUP BY l.loan_id ORDER BY l.loan_id;
