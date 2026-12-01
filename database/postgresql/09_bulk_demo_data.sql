-- BankFlow v4.0
-- Extended synthetic demonstration data

-- ATM operations
INSERT INTO atm_operations (
    atm_id,
    account_id,
    operation_type,
    amount,
    performed_at,
    status,
    reference
)
SELECT
    atm.atm_id,
    a.account_id,
    CASE
        WHEN gs.n % 5 = 0 THEN 'BALANCE_INQUIRY'
        WHEN gs.n % 2 = 0 THEN 'DEPOSIT'
        ELSE 'WITHDRAWAL'
    END,
    CASE
        WHEN gs.n % 5 = 0 THEN 0
        ELSE 5000 + gs.n * 1000
    END,
    TIMESTAMPTZ '2026-09-01 09:00:00+05'
        + gs.n * INTERVAL '1 day',
    CASE
        WHEN gs.n % 13 = 0 THEN 'DECLINED'
        ELSE 'SUCCESS'
    END,
    'V4-DEMO-ATM-' || a.account_id || '-' || gs.n
FROM accounts a
JOIN LATERAL (
    SELECT atm_id
    FROM atms
    WHERE branch_id = a.branch_id
    ORDER BY atm_id
    LIMIT 1
) atm ON TRUE
CROSS JOIN generate_series(1, 50) AS gs(n)
ON CONFLICT (reference) DO NOTHING;

-- Scheduled payments
INSERT INTO standing_orders (
    from_account_id,
    beneficiary_id,
    amount,
    frequency,
    next_run_on,
    status
)
SELECT
    a.account_id,
    b.beneficiary_id,
    15000,
    'MONTHLY',
    CURRENT_DATE + 30,
    'PAUSED'
FROM transfer_beneficiaries b
JOIN LATERAL (
    SELECT account_id
    FROM accounts
    WHERE client_id = b.client_id
    ORDER BY account_id
    LIMIT 1
) a ON TRUE
WHERE NOT EXISTS (
    SELECT 1
    FROM standing_orders s
    WHERE s.from_account_id = a.account_id
      AND s.beneficiary_id = b.beneficiary_id
      AND s.frequency = 'MONTHLY'
);

-- Support ticket messages
INSERT INTO support_ticket_messages (
    ticket_id,
    sender_type,
    message,
    sent_at
)
SELECT
    t.ticket_id,
    v.sender_type,
    v.message,
    t.opened_at + v.delay_time
FROM support_tickets t
CROSS JOIN (
    VALUES
    (
        'CLIENT',
        'Demo: Please check my request.',
        INTERVAL '10 minutes'
    ),
    (
        'EMPLOYEE',
        'Demo: Your request is under review.',
        INTERVAL '20 minutes'
    )
) AS v(sender_type, message, delay_time)
WHERE t.subject = 'Demo support request'
AND NOT EXISTS (
    SELECT 1
    FROM support_ticket_messages m
    WHERE m.ticket_id = t.ticket_id
      AND m.sender_type = v.sender_type
      AND m.message = v.message
);
