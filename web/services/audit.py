from datetime import datetime, timezone


def init_audit_db(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)


def log_action(db, username, action, entity_type, entity_id):
    db.execute("""
        INSERT INTO audit_logs
        (username, action, entity_type, entity_id, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        str(username)[:80],
        str(action)[:60],
        str(entity_type)[:60],
        str(entity_id)[:100],
        datetime.now(timezone.utc).isoformat(timespec="seconds")
    ))


def get_audit_logs(db, username="", action="", limit=300):
    conditions = []
    params = []

    if username:
        conditions.append("username LIKE ?")
        params.append("%" + username[:80] + "%")

    if action:
        conditions.append("action = ?")
        params.append(action[:60])

    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    sql = (
        "SELECT id, username, action, entity_type, "
        "entity_id, created_at FROM audit_logs"
        + where + " ORDER BY id DESC LIMIT ?"
    )

    params.append(max(1, min(int(limit), 500)))

    rows = db.execute(sql, params).fetchall()
    return [dict(row) for row in rows]
