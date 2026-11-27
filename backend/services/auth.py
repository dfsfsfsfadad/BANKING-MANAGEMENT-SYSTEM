from sqlalchemy import text
from werkzeug.security import generate_password_hash
from backend.database import engine


def create_user(username, password, role="staff"):
    username = username.strip().lower()

    if not username or len(username) > 80:
        raise ValueError("Invalid username")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters")

    if role not in ("admin", "staff"):
        raise ValueError("Invalid role")

    with engine.begin() as db:
        user_id = db.execute(
            text("""
                INSERT INTO staff_users
                    (username, password_hash, role)
                VALUES
                    (:username, :password_hash, :role)
                RETURNING id
            """),
            {
                "username": username,
                "password_hash": generate_password_hash(password),
                "role": role
            }
        ).scalar_one()

    return user_id


def authenticate_user(username, password):
    from werkzeug.security import check_password_hash

    username = username.strip().lower()

    if not username or len(username) > 80:
        return None

    if not password or len(password) > 200:
        return None

    with engine.connect() as db:
        user = db.execute(
            text("""
                SELECT id, username, password_hash, role
                FROM staff_users
                WHERE username = :username AND active = 1
            """),
            {"username": username}
        ).mappings().first()

    if not user:
        return None

    if not check_password_hash(user["password_hash"], password):
        return None

    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }
