def get_finance_stats(db):
    totals = db.execute('''
        SELECT c.code AS currency,
            ROUND(SUM(CASE WHEN tt.name='CASH_IN'
                THEN ABS(t.amount) ELSE 0 END),2) AS income,
            ROUND(SUM(CASE WHEN tt.name IN ('CASH_OUT','PAYMENT','FEE')
                THEN ABS(t.amount) ELSE 0 END),2) AS expense
        FROM transactions t
        JOIN transaction_types tt
          ON tt.transaction_type_id=t.transaction_type_id
        JOIN accounts a ON a.account_id=t.account_id
        JOIN currencies c ON c.currency_id=a.currency_id
        GROUP BY c.code
        ORDER BY c.code
    ''').fetchall()

    monthly = db.execute('''
        SELECT SUBSTR(t.occurred_at,1,7) AS month,
            c.code AS currency,
            ROUND(SUM(CASE WHEN tt.name='CASH_IN'
                THEN ABS(t.amount) ELSE 0 END),2) AS income,
            ROUND(SUM(CASE WHEN tt.name IN ('CASH_OUT','PAYMENT','FEE')
                THEN ABS(t.amount) ELSE 0 END),2) AS expense
        FROM transactions t
        JOIN transaction_types tt
          ON tt.transaction_type_id=t.transaction_type_id
        JOIN accounts a ON a.account_id=t.account_id
        JOIN currencies c ON c.currency_id=a.currency_id
        WHERE t.occurred_at >= date('now','start of month','-11 months')
        GROUP BY SUBSTR(t.occurred_at,1,7),c.code
        ORDER BY month,currency
    ''').fetchall()

    return {
        "totals": [dict(r) for r in totals],
        "monthly": [dict(r) for r in monthly]
    }
