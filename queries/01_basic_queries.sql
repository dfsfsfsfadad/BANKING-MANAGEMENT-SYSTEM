-- 1. Клиенттер тізімі
SELECT client_id, full_name, registered_at FROM clients ORDER BY client_id LIMIT 20;
-- 2. Белсенді шоттар
SELECT account_id, iban, balance, status FROM accounts WHERE status='ACTIVE' ORDER BY account_id LIMIT 20;
-- 3. Карталар
SELECT card_id, last4, card_type, status FROM cards ORDER BY card_id LIMIT 20;
