from datetime import date, timedelta
from sqlalchemy import text
from backend.database import engine


def get_dashboard():
    with engine.connect() as db:

        def rows(sql, params=None):
            return [
                dict(row)
                for row in db.execute(
                    text(sql), params or {}
                ).mappings()
            ]

        counts = {
            table: db.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar()
            for table in (
                "clients", "accounts", "transactions",
                "transfers", "loans", "deposits",
                "cards", "payments", "branches"
            )
        }

        balances = rows("""
            SELECT c.code,
                   COUNT(*) AS accounts,
                   ROUND(SUM(a.balance), 2) AS total
            FROM accounts a
            JOIN currencies c ON c.currency_id = a.currency_id
            GROUP BY c.code
            ORDER BY c.code
        """)

        latest = rows("""
            SELECT t.transaction_id, a.iban,
                   ty.name AS type, t.amount,
                   t.occurred_at, t.description
            FROM transactions t
            JOIN accounts a ON a.account_id = t.account_id
            JOIN transaction_types ty
                ON ty.transaction_type_id = t.transaction_type_id
            ORDER BY t.transaction_id DESC
            LIMIT 8
        """)

        account_status = rows("""
            SELECT status AS name, COUNT(*) AS total
            FROM accounts
            GROUP BY status
            ORDER BY total DESC
        """)

        currency_distribution = [
            {"name": r["code"], "value": r["accounts"]}
            for r in balances
        ]

        recent_transfers = rows("""
            SELECT t.transfer_id, t.amount,
                   t.status, t.created_at,
                   c.code AS currency
            FROM transfers t
            JOIN currencies c ON c.currency_id = t.currency_id
            ORDER BY t.transfer_id DESC
            LIMIT 5
        """)

        latest_date = db.execute(text("""
            SELECT MAX(SUBSTR(occurred_at, 1, 10))
            FROM transactions
        """)).scalar()

        end_date = date.today()

        if latest_date:
            end_date = max(end_date, date.fromisoformat(latest_date))

        start_date = end_date - timedelta(days=89)

        activity_90 = rows("""
            SELECT SUBSTR(t.occurred_at, 1, 10) AS day,
                   c.code AS currency,
                   COUNT(*) AS operations,
                   ROUND(SUM(ABS(t.amount)), 2) AS volume
            FROM transactions t
            JOIN accounts a ON a.account_id = t.account_id
            JOIN currencies c ON c.currency_id = a.currency_id
            WHERE SUBSTR(t.occurred_at, 1, 10)
                  BETWEEN :start_date AND :end_date
            GROUP BY SUBSTR(t.occurred_at, 1, 10), c.code
            ORDER BY day, currency
        """, {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        })

        for row in activity_90:
            row["volume"] = float(row["volume"] or 0)

        daily_activity = []

        for offset in range(29, -1, -1):
            day = (end_date - timedelta(days=offset)).isoformat()
            records = [r for r in activity_90 if r["day"] == day]

            daily_activity.append({
                "day": day,
                "operations": sum(r["operations"] for r in records),
                "volume": sum(r["volume"] for r in records)
            })

    return {
        "counts": counts,
        "balances": balances,
        "latest": latest,
        "account_status": account_status,
        "currency_distribution": currency_distribution,
        "daily_activity": daily_activity,
        "recent_transfers": recent_transfers,
        "activity_90": activity_90,
        "active": "home"
    }
