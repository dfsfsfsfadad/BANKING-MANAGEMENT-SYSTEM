-- BankFlow v4.0
-- Database functions

-- @statement
CREATE OR REPLACE FUNCTION bf_unread_notifications(
    p_client_id INTEGER
)
RETURNS BIGINT
LANGUAGE SQL
STABLE
AS $$
    SELECT COUNT(*)
    FROM customer_notifications
    WHERE client_id = p_client_id
      AND read_at IS NULL;
$$;

-- @statement
CREATE OR REPLACE FUNCTION bf_pending_installments(
    p_loan_id INTEGER
)
RETURNS NUMERIC
LANGUAGE SQL
STABLE
AS $$
    SELECT COALESCE(
        SUM(principal_due + interest_due), 0
    )
    FROM loan_installments
    WHERE loan_id = p_loan_id
      AND status <> 'PAID';
$$;
