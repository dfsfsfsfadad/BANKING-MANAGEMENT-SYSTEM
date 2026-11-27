from datetime import datetime, timezone
import sqlite3

def init_security_db(auth_db):
    with sqlite3.connect(auth_db) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS login_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                user_agent TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def log_login(auth_db, username, ip, agent, status):
    with sqlite3.connect(auth_db) as db:
        db.execute("""
            INSERT INTO login_history
            (username, ip_address, user_agent, status, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            username[:80],
            ip[:100],
            agent[:300],
            status,
            datetime.now(timezone.utc).isoformat(timespec="seconds")
        ))

def get_login_history(
    auth_db, username="", ip="", status="",
    date_from="", date_to="", limit=100
):
    filters = []
    params = []

    if username:
        filters.append("username LIKE ?")
        params.append("%" + username[:80] + "%")

    if ip:
        filters.append("ip_address LIKE ?")
        params.append("%" + ip[:100] + "%")

    if status in ("SUCCESS", "FAILED"):
        filters.append("status = ?")
        params.append(status)

    if date_from:
        filters.append("SUBSTR(created_at,1,10) >= ?")
        params.append(date_from)

    if date_to:
        filters.append("SUBSTR(created_at,1,10) <= ?")
        params.append(date_to)

    where = " WHERE " + " AND ".join(filters) if filters else ""
    limit = max(1, min(int(limit), 500))

    query = (
        "SELECT username, ip_address, user_agent, status, created_at "
        "FROM login_history" + where +
        " ORDER BY id DESC LIMIT ?"
    )

    params.append(limit)

    with sqlite3.connect(auth_db) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(query, params).fetchall()

    return [dict(row) for row in rows]
