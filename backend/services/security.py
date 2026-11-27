from fastapi import Request, HTTPException
from sqlalchemy import text
from backend.database import engine


def get_current_user(request: Request):
    user_id = request.session.get("user_id")

    if not user_id:
        return None

    with engine.connect() as db:
        user = db.execute(
            text("""
                SELECT id, username, role
                FROM staff_users
                WHERE id = :id AND active = 1
            """),
            {"id": user_id}
        ).mappings().first()

    if not user:
        request.session.clear()
        return None

    return dict(user)


def require_user(request: Request):
    user = get_current_user(request)

    if not user:
        raise HTTPException(401, "Authentication required")

    return user


def require_admin(request: Request):
    user = require_user(request)

    if user["role"] != "admin":
        raise HTTPException(403, "Administrator access required")

    return user
