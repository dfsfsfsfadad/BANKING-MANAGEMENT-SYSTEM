import logging
from backend.services.audit import log_action
import secrets
import time
from pathlib import Path
from threading import Lock

from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text

from backend.database import engine
from backend.services.auth import authenticate_user

router = APIRouter()

ROOT = Path(__file__).resolve().parents[2]
templates = Jinja2Templates(directory=str(ROOT / "backend/templates"))

attempts = {}
attempts_lock = Lock()


def render_login(request, error=None, status_code=200):
    token = request.session.setdefault(
        "csrf_token", secrets.token_hex(32)
    )

    return templates.TemplateResponse(
        request=request,
        name="login_fastapi.html",
        context={
            "csrf_token": token,
            "error": error
        },
        status_code=status_code
    )


@router.get("/login", name="login")
def login_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=303)

    return render_login(request)


@router.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(...)
):
    expected = request.session.get("csrf_token", "")

    if not expected or not secrets.compare_digest(expected, csrf_token):
        raise HTTPException(403, "CSRF validation failed")

    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()

    with attempts_lock:
        recent = [t for t in attempts.get(ip, []) if now - t < 300]

        if len(recent) >= 10:
            return render_login(
                request, "Too many attempts. Try again later.", 429
            )

        recent.append(now)
        attempts[ip] = recent

    user = authenticate_user(username, password)

    with engine.begin() as db:
        db.execute(
            text("""
                INSERT INTO login_history
                (username, ip_address, user_agent, status, created_at)
                VALUES (:username, :ip, :agent, :status, :created)
            """),
            {
                "username": username[:80],
                "ip": ip[:100],
                "agent": request.headers.get("user-agent", "")[:300],
                "status": "SUCCESS" if user else "FAILED",
                "created": __import__("datetime").datetime.now(
                    __import__("datetime").timezone.utc
                ).isoformat(timespec="seconds")
            }
        )

    if not user:
        return render_login(request, "Invalid username or password", 401)

    with attempts_lock:
        attempts.pop(ip, None)

    request.session.clear()
    request.session.update({
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "csrf_token": secrets.token_hex(32)
    })

    return RedirectResponse("/", status_code=303)


@router.post("/logout", name="logout")
def logout(request: Request, csrf_token: str = Form(...)):
    expected = request.session.get("csrf_token", "")

    if not expected or not secrets.compare_digest(expected, csrf_token):
        raise HTTPException(403, "CSRF validation failed")

    try:
        username = request.session.get("username")
        user_id = request.session.get("user_id")

        if username and user_id is not None:
            with engine.begin() as db:
                log_action(
                    db, username, "LOGOUT",
                    "STAFF_USER", user_id
                )
    except Exception:
        logging.exception("Logout audit failed")

    request.session.clear()

    return RedirectResponse("/login", status_code=303)
