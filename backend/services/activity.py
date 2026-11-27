from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from backend.database import engine


def get_activity_stats():
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    since = (now - timedelta(days=7)).isoformat(timespec="seconds")

    with engine.connect() as db:
        summary = db.execute(text("""
            SELECT
                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                    AND SUBSTR(created_at,1,10) = :today
                ) AS today_logins,

                COUNT(DISTINCT username) FILTER (
                    WHERE status = 'SUCCESS'
                    AND created_at >= :since
                ) AS unique_users,

                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                    AND created_at >= :since
                ) AS success_count,

                COUNT(*) FILTER (
                    WHERE status = 'FAILED'
                    AND created_at >= :since
                ) AS failed_count

            FROM login_history
        """), {
            "today": today,
            "since": since
        }).mappings().one()

        daily = db.execute(text("""
            SELECT SUBSTR(created_at,1,10) AS day,
                   COUNT(*) FILTER (
                       WHERE status = 'SUCCESS'
                   ) AS success,
                   COUNT(*) FILTER (
                       WHERE status = 'FAILED'
                   ) AS failed
            FROM login_history
            WHERE created_at >= :since
            GROUP BY SUBSTR(created_at,1,10)
            ORDER BY day
        """), {
            "since": since
        }).mappings().all()

    return {
        **dict(summary),
        "daily": [dict(row) for row in daily]
    }
