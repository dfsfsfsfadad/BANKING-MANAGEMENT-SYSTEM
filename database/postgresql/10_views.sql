-- BankFlow v4.0
-- Analytical views

CREATE OR REPLACE VIEW v_branch_overview AS
SELECT
    b.branch_id,
    b.name,
    b.city,
    (SELECT COUNT(*) FROM clients c
     WHERE c.branch_id = b.branch_id) AS total_clients,
    (SELECT COUNT(*) FROM accounts a
     WHERE a.branch_id = b.branch_id) AS total_accounts,
    (SELECT COUNT(*) FROM employees e
     WHERE e.branch_id = b.branch_id) AS total_employees,
    (SELECT COUNT(*) FROM atms t
     WHERE t.branch_id = b.branch_id) AS total_atms
FROM branches b;

CREATE OR REPLACE VIEW v_client_accounts AS
SELECT
    c.client_id,
    c.full_name,
    a.account_id,
    a.iban,
    at.name AS account_type,
    cur.code AS currency,
    a.balance,
    a.status
FROM clients c
JOIN accounts a ON c.client_id = a.client_id
JOIN account_types at
    ON a.account_type_id = at.account_type_id
JOIN currencies cur
    ON a.currency_id = cur.currency_id;

CREATE OR REPLACE VIEW v_atm_statistics AS
SELECT
    t.atm_id,
    t.terminal_code,
    b.city,
    cur.code AS currency,
    COUNT(o.operation_id) AS total_operations,
    COUNT(*) FILTER (
        WHERE o.status = 'SUCCESS'
    ) AS successful_operations,
    COUNT(*) FILTER (
        WHERE o.status = 'DECLINED'
    ) AS declined_operations,
    COALESCE(SUM(o.amount) FILTER (
        WHERE o.status = 'SUCCESS'
        AND o.operation_type = 'WITHDRAWAL'
    ), 0) AS total_withdrawals
FROM atms t
JOIN branches b ON t.branch_id = b.branch_id
JOIN atm_operations o ON t.atm_id = o.atm_id
JOIN accounts a ON o.account_id = a.account_id
JOIN currencies cur ON a.currency_id = cur.currency_id
GROUP BY t.atm_id, t.terminal_code, b.city, cur.code;

CREATE OR REPLACE VIEW v_loan_statistics AS
SELECT
    l.loan_id,
    c.full_name,
    l.principal,
    cur.code AS currency,
    l.status,
    COUNT(i.installment_id) AS total_installments,
    COUNT(i.installment_id) FILTER (
        WHERE i.status = 'PAID'
    ) AS paid_installments,
    COALESCE(SUM(i.principal_due + i.interest_due)
        FILTER (WHERE i.status <> 'PAID'), 0
    ) AS scheduled_unpaid_amount
FROM loans l
JOIN clients c ON l.client_id = c.client_id
JOIN currencies cur ON l.currency_id = cur.currency_id
LEFT JOIN loan_installments i ON l.loan_id = i.loan_id
GROUP BY l.loan_id, c.full_name, l.principal,
         cur.code, l.status;

CREATE OR REPLACE VIEW v_support_statistics AS
SELECT
    c.client_id,
    c.full_name,
    COUNT(t.ticket_id) AS total_tickets,
    COUNT(t.ticket_id) FILTER (
        WHERE t.status = 'OPEN'
    ) AS open_tickets,
    COUNT(t.ticket_id) FILTER (
        WHERE t.status = 'RESOLVED'
    ) AS resolved_tickets
FROM clients c
LEFT JOIN support_tickets t
    ON c.client_id = t.client_id
GROUP BY c.client_id, c.full_name;
