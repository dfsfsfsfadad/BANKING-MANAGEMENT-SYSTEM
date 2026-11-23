import sqlite3
from datetime import datetime, timezone, timedelta


def get_activity_stats(auth_db):
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    since = (now - timedelta(days=7)).isoformat(timespec="seconds")

    with sqlite3.connect(auth_db) as db:
        db.row_factory = sqlite3.Row

        summary = db.execute('''
            SELECT
                SUM(CASE WHEN status='SUCCESS'
                    AND SUBSTR(created_at,1,10)=?
                    THEN 1 ELSE 0 END) AS today_logins,

                COUNT(DISTINCT CASE WHEN status='SUCCESS'
                    AND created_at>=?
                    THEN username END) AS unique_users,

                SUM(CASE WHEN status='SUCCESS'
                    AND created_at>=?
                    THEN 1 ELSE 0 END) AS success_count,

                SUM(CASE WHEN status='FAILED'
                    AND created_at>=?
                    THEN 1 ELSE 0 END) AS failed_count

            FROM login_history
        ''', (today, since, since, since)).fetchone()

        daily = db.execute('''
            SELECT SUBSTR(created_at,1,10) AS day,
                   SUM(CASE WHEN status='SUCCESS'
                       THEN 1 ELSE 0 END) AS success,
                   SUM(CASE WHEN status='FAILED'
                       THEN 1 ELSE 0 END) AS failed
            FROM login_history
            WHERE created_at>=?
            GROUP BY SUBSTR(created_at,1,10)
            ORDER BY day
        ''', (since,)).fetchall()

    return {
        "today_logins": summary["today_logins"] or 0,
        "unique_users": summary["unique_users"] or 0,
        "success_count": summary["success_count"] or 0,
        "failed_count": summary["failed_count"] or 0,
        "daily": [dict(row) for row in daily]
    }
