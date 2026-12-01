-- BankFlow v4.0
-- Database triggers

-- @statement
CREATE OR REPLACE FUNCTION bf_touch_card_limits()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;

-- @statement
DROP TRIGGER IF EXISTS trg_bf_card_limits ON card_limits;

-- @statement
CREATE TRIGGER trg_bf_card_limits
BEFORE UPDATE ON card_limits
FOR EACH ROW
EXECUTE FUNCTION bf_touch_card_limits();

-- @statement
CREATE OR REPLACE FUNCTION bf_check_standing_order()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM accounts a
        JOIN transfer_beneficiaries b
            ON a.client_id = b.client_id
        WHERE a.account_id = NEW.from_account_id
          AND b.beneficiary_id = NEW.beneficiary_id
    ) THEN
        RAISE EXCEPTION
            'Account and beneficiary must belong to the same client';
    END IF;

    RETURN NEW;
END;
$$;

-- @statement
DROP TRIGGER IF EXISTS trg_bf_standing_order ON standing_orders;

-- @statement
CREATE TRIGGER trg_bf_standing_order
BEFORE INSERT OR UPDATE ON standing_orders
FOR EACH ROW
EXECUTE FUNCTION bf_check_standing_order();
