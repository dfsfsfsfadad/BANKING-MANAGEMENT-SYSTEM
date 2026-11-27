from sqlalchemy import text

def get_finance_stats(db):
    totals = db.execute(text('''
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
    ''')).mappings().all()

    monthly = db.execute(text('''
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
        WHERE t.occurred_at >= TO_CHAR(DATE_TRUNC('month', CURRENT_DATE) - INTERVAL '11 months', 'YYYY-MM-DD')
        GROUP BY SUBSTR(t.occurred_at,1,7),c.code
        ORDER BY month,currency
    ''')).mappings().all()

    return {
        "totals": [dict(r) for r in totals],
        "monthly": [dict(r) for r in monthly]
    }
