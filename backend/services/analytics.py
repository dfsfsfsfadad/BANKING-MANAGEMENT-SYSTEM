from sqlalchemy import text
from backend.database import engine


def get_analytics():
    with engine.connect() as db:

        def rows(sql):
            return [
                dict(row)
                for row in db.execute(text(sql)).mappings()
            ]

        branches = rows("""
            SELECT b.name,
                   COUNT(DISTINCT c.client_id) AS clients,
                   COUNT(DISTINCT a.account_id) AS accounts
            FROM branches b
            LEFT JOIN clients c ON c.branch_id = b.branch_id
            LEFT JOIN accounts a ON a.branch_id = b.branch_id
            GROUP BY b.branch_id, b.name
            ORDER BY accounts DESC
        """)

        loans = rows("""
            SELECT status,
                   COUNT(*) AS count,
                   ROUND(SUM(principal), 2) AS principal
            FROM loans
            GROUP BY status
        """)

        monthly = rows("""
            SELECT SUBSTR(occurred_at, 1, 7) AS month,
                   COUNT(*) AS count,
                   ROUND(SUM(amount), 2) AS amount
            FROM transactions
            GROUP BY SUBSTR(occurred_at, 1, 7)
            ORDER BY month DESC
            LIMIT 12
        """)

        transfer_stats = rows("""
            SELECT c.code AS currency,
                   COUNT(*) AS count,
                   ROUND(SUM(t.amount), 2) AS total
            FROM transfers t
            JOIN currencies c
                ON c.currency_id = t.currency_id
            WHERE t.status = 'COMPLETED'
            GROUP BY c.code
        """)

    return {
        "branches": branches,
        "loans": loans,
        "monthly": monthly,
        "transfer_stats": transfer_stats,
        "active": "analytics"
    }
