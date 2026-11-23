-- Run AFTER 01_create_tables.sql and 02_insert_data.sql.
PRAGMA foreign_keys = ON;
CREATE INDEX IF NOT EXISTS idx_clients_branch ON clients(branch_id);
CREATE INDEX IF NOT EXISTS idx_accounts_client ON accounts(client_id);
CREATE INDEX IF NOT EXISTS idx_accounts_branch ON accounts(branch_id);
CREATE INDEX IF NOT EXISTS idx_transactions_account_date ON transactions(account_id,occurred_at);
CREATE INDEX IF NOT EXISTS idx_transfers_from_date ON transfers(from_account_id,created_at);
CREATE INDEX IF NOT EXISTS idx_transfers_to_date ON transfers(to_account_id,created_at);
CREATE INDEX IF NOT EXISTS idx_loans_due_status ON loans(due_date,status);
CREATE INDEX IF NOT EXISTS idx_deposits_client ON deposits(client_id);
CREATE INDEX IF NOT EXISTS idx_payments_account ON payments(account_id);
CREATE TRIGGER IF NOT EXISTS trg_transfer_currency_insert BEFORE INSERT ON transfers
BEGIN
 SELECT CASE WHEN (SELECT currency_id FROM accounts WHERE account_id=NEW.from_account_id) <> NEW.currency_id OR (SELECT currency_id FROM accounts WHERE account_id=NEW.to_account_id) <> NEW.currency_id THEN RAISE(ABORT,'Transfer currency mismatch') END;
END;
CREATE TRIGGER IF NOT EXISTS trg_transfer_currency_update BEFORE UPDATE OF from_account_id,to_account_id,currency_id ON transfers
BEGIN
 SELECT CASE WHEN (SELECT currency_id FROM accounts WHERE account_id=NEW.from_account_id) <> NEW.currency_id OR (SELECT currency_id FROM accounts WHERE account_id=NEW.to_account_id) <> NEW.currency_id THEN RAISE(ABORT,'Transfer currency mismatch') END;
END;
CREATE TRIGGER IF NOT EXISTS trg_deposit_owner_insert BEFORE INSERT ON deposits
BEGIN
 SELECT CASE WHEN (SELECT client_id FROM accounts WHERE account_id=NEW.account_id) <> NEW.client_id THEN RAISE(ABORT,'Deposit account owner mismatch') END;
END;
CREATE TRIGGER IF NOT EXISTS trg_deposit_owner_update BEFORE UPDATE OF account_id,client_id ON deposits
BEGIN
 SELECT CASE WHEN (SELECT client_id FROM accounts WHERE account_id=NEW.account_id) <> NEW.client_id THEN RAISE(ABORT,'Deposit account owner mismatch') END;
END;
