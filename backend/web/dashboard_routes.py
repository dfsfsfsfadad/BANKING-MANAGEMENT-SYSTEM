from pathlib import Path

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text

from backend.database import engine
from backend.services.dashboard import get_dashboard
from backend.services.sections import SECTIONS
from backend.services.security import get_current_user

router = APIRouter()

ROOT = Path(__file__).resolve().parents[2]

templates = Jinja2Templates(
    directory=str(ROOT / "backend/templates")
)


def render_page(request, template, user, context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={
            **context,
            "current_user": user["username"],
            "current_role": user["role"],
            "csrf_token": request.session.get("csrf_token", ""),
            "get_flashed_messages": lambda **kwargs: request.session.pop("flash", []),
            "write_enabled": True
        }
    )


@router.get("/", name="home")
def home(request: Request):
    user = get_current_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    return render_page(
        request,
        "home.html",
        user,
        get_dashboard()
    )


@router.get("/data/{section}", name="data")
def data(request: Request, section: str, q: str = ""):
    user = get_current_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    if section not in SECTIONS:
        raise HTTPException(404, "Section not found")

    title, sql = SECTIONS[section]
    q = q.strip()[:80]

    with engine.connect() as db:
        rows = [
            dict(row)
            for row in db.execute(
                text(sql + " LIMIT 500")
            ).mappings()
        ]

    columns = list(rows[0]) if rows else []

    if q:
        rows = [
            row for row in rows
            if any(
                q.lower() in str(value).lower()
                for value in row.values()
            )
        ]

    return render_page(
        request,
        "data.html",
        user,
        {
            "title": title,
            "section": section,
            "rows": rows,
            "columns": columns,
            "q": q,
            "active": section
        }
    )


@router.get("/analytics", name="analytics")
def analytics(request: Request):
    from backend.services.analytics import get_analytics

    user = get_current_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    return render_page(
        request,
        "analytics.html",
        user,
        get_analytics()
    )
