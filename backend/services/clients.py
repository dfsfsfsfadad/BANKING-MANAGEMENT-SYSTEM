import re
from datetime import datetime, timezone

from sqlalchemy import text
from backend.database import engine
from backend.services.audit import log_action


def validate_client(form):
    name = form.get("full_name", "").strip()
    iin = form.get("iin", "").strip()
    phone = form.get("phone", "").strip() or None
    email = form.get("email", "").strip() or None

    if not 2 <= len(name) <= 120:
        raise ValueError("Name must contain 2-120 characters")

    if not re.fullmatch(r"[0-9]{12}", iin):
        raise ValueError("IIN must contain 12 digits")

    if phone and len(phone) > 30:
        raise ValueError("Phone is too long")

    if email and (
        len(email) > 160
        or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
    ):
        raise ValueError("Invalid email")

    try:
        branch = int(form.get("branch_id", ""))
    except (ValueError, TypeError):
        raise ValueError("Select a branch")

    return {
        "full_name": name,
        "iin": iin,
        "phone": phone,
        "email": email,
        "branch_id": branch
    }


def get_branches():
    with engine.connect() as db:
        return [
            dict(row)
            for row in db.execute(text("""
                SELECT branch_id, name
                FROM branches
                ORDER BY name
            """)).mappings()
        ]


def get_client(client_id):
    with engine.connect() as db:
        row = db.execute(text("""
            SELECT * FROM clients
            WHERE client_id = :id
        """), {"id": client_id}).mappings().first()

        return dict(row) if row else None


def create_client(form, username):
    values = validate_client(form)

    values["registered_at"] = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    with engine.begin() as db:
        client_id = db.execute(text("""
            INSERT INTO clients
            (full_name, iin, phone, email, registered_at, branch_id)
            VALUES
            (:full_name, :iin, :phone, :email, :registered_at, :branch_id)
            RETURNING client_id
        """), values).scalar_one()

        log_action(
            db, username, "CLIENT_CREATE", "CLIENT", client_id
        )

    return client_id


def update_client(client_id, form, username):
    values = validate_client(form)
    values["id"] = client_id

    with engine.begin() as db:
        result = db.execute(text("""
            UPDATE clients
            SET full_name = :full_name,
                iin = :iin,
                phone = :phone,
                email = :email,
                branch_id = :branch_id
            WHERE client_id = :id
        """), values)

        if result.rowcount != 1:
            raise ValueError("Client not found")

        log_action(
            db, username, "CLIENT_UPDATE", "CLIENT", client_id
        )


def delete_client(client_id, username):
    with engine.begin() as db:
        result = db.execute(text("""
            DELETE FROM clients
            WHERE client_id = :id
        """), {"id": client_id})

        if result.rowcount != 1:
            raise ValueError("Client not found")

        log_action(
            db, username, "CLIENT_DELETE", "CLIENT", client_id
        )
