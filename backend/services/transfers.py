import secrets
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

from sqlalchemy import text
from backend.database import engine
from backend.services.audit import log_action


def get_accounts():
    with engine.connect() as db:
        return [
            dict(row)
            for row in db.execute(text("""
                SELECT a.account_id,
                       a.iban,
                       a.balance,
                       cur.code AS currency,
                       c.full_name AS client
                FROM accounts a
                JOIN clients c ON c.client_id = a.client_id
                JOIN currencies cur ON cur.currency_id = a.currency_id
                WHERE a.status = 'ACTIVE'
                ORDER BY a.account_id
            """)).mappings()
        ]


def create_transfer(source, target, amount, username):
    try:
        source = int(source)
        target = int(target)
        amount = Decimal(str(amount))
    except (ValueError, TypeError, InvalidOperation):
        raise ValueError("Invalid transfer parameters")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be positive")

    if amount.as_tuple().exponent < -2:
        raise ValueError("Maximum two decimal places")

    if amount > Decimal("100000000"):
        raise ValueError("Transfer exceeds demo limit")

    if source == target:
        raise ValueError("Select different accounts")

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reference = secrets.token_hex(12)

    with engine.begin() as db:
        rows = db.execute(text("""
            SELECT account_id, balance, currency_id, status
            FROM accounts
            WHERE account_id IN (:source, :target)
            ORDER BY account_id
            FOR UPDATE
        """), {
            "source": source,
            "target": target
        }).mappings().all()

        accounts = {r["account_id"]: r for r in rows}

        if len(accounts) != 2:
            raise ValueError("Account not found")

        sender = accounts[source]
        receiver = accounts[target]

        if sender["status"] != "ACTIVE" or receiver["status"] != "ACTIVE":
            raise ValueError("Account is inactive")

        if sender["currency_id"] != receiver["currency_id"]:
            raise ValueError("Currencies must match")

        if sender["balance"] < amount:
            raise ValueError("Insufficient funds")

        type_id = db.execute(text("""
            SELECT transaction_type_id
            FROM transaction_types
            WHERE name = 'TRANSFER'
        """)).scalar_one_or_none()

        if type_id is None:
            raise ValueError("Transfer transaction type not found")

        db.execute(text("""
            UPDATE accounts
            SET balance = balance - :amount
            WHERE account_id = :id
        """), {"amount": amount, "id": source})

        db.execute(text("""
            UPDATE accounts
            SET balance = balance + :amount
            WHERE account_id = :id
        """), {"amount": amount, "id": target})

        transfer_id = db.execute(text("""
            INSERT INTO transfers
            (from_account_id, to_account_id, amount,
             currency_id, created_at, status)
            VALUES
            (:source, :target, :amount,
             :currency, :created, 'COMPLETED')
            RETURNING transfer_id
        """), {
            "source": source,
            "target": target,
            "amount": amount,
            "currency": sender["currency_id"],
            "created": now
        }).scalar_one()

        for account_id, direction in (
            (source, "OUT"),
            (target, "IN")
        ):
            db.execute(text("""
                INSERT INTO transactions
                (account_id, transaction_type_id, amount,
                 occurred_at, description, reference)
                VALUES
                (:account, :type, :amount,
                 :created, :description, :reference)
            """), {
                "account": account_id,
                "type": type_id,
                "amount": amount,
                "created": now,
                "description": "Demo transfer: " + direction,
                "reference": reference + "-" + direction
            })

        log_action(
            db, username, "TRANSFER_CREATE",
            "TRANSFER", transfer_id
        )

    return transfer_id
