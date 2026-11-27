CREATE INDEX IF NOT EXISTS idx_clients_branch ON clients(branch_id);
CREATE INDEX IF NOT EXISTS idx_accounts_client ON accounts(client_id);
CREATE INDEX IF NOT EXISTS idx_accounts_branch ON accounts(branch_id);
CREATE INDEX IF NOT EXISTS idx_transactions_account_date ON transactions(account_id, occurred_at);
CREATE INDEX IF NOT EXISTS idx_transfers_from_date ON transfers(from_account_id, created_at);
CREATE INDEX IF NOT EXISTS idx_transfers_to_date ON transfers(to_account_id, created_at);
CREATE INDEX IF NOT EXISTS idx_loans_due_status ON loans(due_date, status);
CREATE INDEX IF NOT EXISTS idx_deposits_client ON deposits(client_id);
CREATE INDEX IF NOT EXISTS idx_payments_account ON payments(account_id);

CREATE OR REPLACE FUNCTION check_transfer_currency()
RETURNS TRIGGER AS $$
BEGIN
    IF (SELECT currency_id FROM accounts
        WHERE account_id = NEW.from_account_id)
        IS DISTINCT FROM NEW.currency_id
    OR (SELECT currency_id FROM accounts
        WHERE account_id = NEW.to_account_id)
        IS DISTINCT FROM NEW.currency_id
    THEN
        RAISE EXCEPTION 'Transfer currency mismatch';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_transfer_currency
BEFORE INSERT OR UPDATE OF from_account_id, to_account_id, currency_id
ON transfers
FOR EACH ROW
EXECUTE FUNCTION check_transfer_currency();

CREATE OR REPLACE FUNCTION check_deposit_owner()
RETURNS TRIGGER AS $$
BEGIN
    IF (SELECT client_id FROM accounts
        WHERE account_id = NEW.account_id)
        IS DISTINCT FROM NEW.client_id
    THEN
        RAISE EXCEPTION 'Deposit account owner mismatch';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_deposit_owner
BEFORE INSERT OR UPDATE OF account_id, client_id
ON deposits
FOR EACH ROW
EXECUTE FUNCTION check_deposit_owner();
