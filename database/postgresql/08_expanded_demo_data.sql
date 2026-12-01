-- Run after 07_expanded_schema.sql. Repeatable synthetic/demo records only.
-- No real customer information, card numbers, or actual exchange-rate claims.
BEGIN;
INSERT INTO employees (branch_id,full_name,position,work_email,hired_on)
SELECT b.branch_id, 'Demo Employee ' || b.branch_id, 'Bank Consultant',
       'demo.employee.' || b.branch_id || '@example.test', DATE '2025-03-01'
FROM branches b
ON CONFLICT (work_email) DO NOTHING;

INSERT INTO atms (branch_id,terminal_code,address,installed_on)
SELECT b.branch_id, 'DEMO-ATM-' || b.branch_id, b.address, DATE '2025-06-01'
FROM branches b
ON CONFLICT (terminal_code) DO NOTHING;

INSERT INTO transfer_beneficiaries (client_id,nickname,recipient_name,recipient_iban,bank_name)
SELECT c.client_id, 'Demo Recipient', 'Fictional Recipient',
       'DEMO-IBAN-' || c.client_id, 'Training Bank'
FROM clients c
ON CONFLICT (client_id,recipient_iban) DO NOTHING;

INSERT INTO card_limits (card_id,daily_purchase_limit,daily_cash_limit)
SELECT card_id, 250000.00, 100000.00 FROM cards
ON CONFLICT (card_id) DO NOTHING;

INSERT INTO customer_notifications (client_id,category,title,message,created_at)
SELECT c.client_id,'GENERAL','Welcome to BankFlow',
       'Educational notification - no action required.',TIMESTAMPTZ '2026-01-01 12:00:00+00'
FROM clients c
WHERE NOT EXISTS (
 SELECT 1 FROM customer_notifications n
 WHERE n.client_id=c.client_id AND n.title='Welcome to BankFlow'
);

INSERT INTO loan_applications (client_id,branch_id,requested_amount,currency_id,term_months,purpose,status,submitted_at)
SELECT c.client_id,c.branch_id,100000.00,cur.currency_id,12,
       'Educational test application','SUBMITTED',TIMESTAMPTZ '2026-01-02 12:00:00+00'
FROM clients c CROSS JOIN currencies cur
WHERE cur.code='KZT' AND NOT EXISTS(
 SELECT 1 FROM loan_applications a
 WHERE a.client_id=c.client_id AND a.purpose='Educational test application'
);

INSERT INTO loan_installments (loan_id,installment_number,due_on,principal_due,interest_due)
SELECT l.loan_id, gs.n,
       CAST(l.start_date AS DATE) + (gs.n*30),
       ROUND(l.principal::numeric/12,2),
       ROUND(l.principal::numeric*l.annual_rate::numeric/100/12,2)
FROM loans l CROSS JOIN generate_series(1,12) AS gs(n)
ON CONFLICT (loan_id,installment_number) DO NOTHING;

INSERT INTO support_tickets (client_id,subject,description,priority,status,opened_at)
SELECT c.client_id,'Demo support request','Educational support ticket','NORMAL','OPEN',
       TIMESTAMPTZ '2026-01-03 12:00:00+00'
FROM clients c
WHERE NOT EXISTS(
 SELECT 1 FROM support_tickets t
 WHERE t.client_id=c.client_id AND t.subject='Demo support request'
);

INSERT INTO exchange_rate_history(base_currency_id,quote_currency_id,rate,effective_on,source)
SELECT b.currency_id, q.currency_id, 500.00000000, DATE '2026-01-01', 'FICTIONAL DEMO RATE'
FROM currencies b CROSS JOIN currencies q
WHERE b.code='USD' AND q.code='KZT'
ON CONFLICT (base_currency_id,quote_currency_id,effective_on) DO NOTHING;
COMMIT;
