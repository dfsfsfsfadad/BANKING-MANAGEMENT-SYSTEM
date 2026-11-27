from datetime import datetime, date, timezone
from zoneinfo import ZoneInfo
from sqlalchemy import text
from backend.database import engine

ACTIONS = (
    "CLIENT_CREATE",
    "CLIENT_UPDATE",
    "CLIENT_DELETE",
    "TRANSFER_CREATE",
    "LOGOUT"
)


def valid_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except (ValueError, TypeError):
        return ""


def get_login_history(username="", ip="", status="",
                      date_from="", date_to=""):

    filters = []
    params = {}

    if username:
        filters.append("username ILIKE :username")
        params["username"] = "%" + username[:80] + "%"

    if ip:
        filters.append("ip_address LIKE :ip")
        params["ip"] = "%" + ip[:100] + "%"

    if status in ("SUCCESS", "FAILED"):
        filters.append("status = :status")
        params["status"] = status

    if valid_date(date_from):
        filters.append("SUBSTR(created_at,1,10) >= :date_from")
        params["date_from"] = date_from

    if valid_date(date_to):
        filters.append("SUBSTR(created_at,1,10) <= :date_to")
        params["date_to"] = date_to

    sql = """
        SELECT username, ip_address, user_agent,
               status, created_at
        FROM login_history
    """

    if filters:
        sql += " WHERE " + " AND ".join(filters)

    sql += " ORDER BY id DESC LIMIT 500"

    with engine.connect() as db:
        return [
            dict(row)
            for row in db.execute(text(sql), params).mappings()
        ]


def log_action(db, username, action, entity_type, entity_id):
    db.execute(text("""
        INSERT INTO audit_logs
        (username, action, entity_type, entity_id, created_at)
        VALUES
        (:username, :action, :entity_type, :entity_id, :created_at)
    """), {
        "username": username,
        "action": action,
        "entity_type": entity_type,
        "entity_id": str(entity_id),
        "created_at": datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        )
    })


def get_audit_logs(username="", action=""):
    filters = []
    params = {}

    if username:
        filters.append("username ILIKE :username")
        params["username"] = "%" + username[:80] + "%"

    if action in ACTIONS:
        filters.append("action = :action")
        params["action"] = action

    sql = """
        SELECT id, username, action, entity_type,
               entity_id, created_at
        FROM audit_logs
    """

    if filters:
        sql += " WHERE " + " AND ".join(filters)

    sql += " ORDER BY id DESC LIMIT 300"

    with engine.connect() as db:
        records = [
            dict(row)
            for row in db.execute(text(sql), params).mappings()
        ]

    for row in records:
        try:
            row["local_time"] = datetime.fromisoformat(
                row["created_at"]
            ).astimezone(
                ZoneInfo("Asia/Almaty")
            ).strftime("%d.%m.%Y %H:%M:%S")
        except (ValueError, TypeError):
            row["local_time"] = row["created_at"]

    return records
