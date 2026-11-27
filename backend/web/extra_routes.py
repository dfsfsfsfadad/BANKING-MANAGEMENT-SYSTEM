from datetime import datetime, timezone

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse, StreamingResponse
from fastapi.encoders import jsonable_encoder

from backend.database import engine
from backend.services.security import get_current_user
from backend.services.finance import get_finance_stats
from backend.services.activity import get_activity_stats
from backend.services.audit import (
    get_login_history, get_audit_logs, ACTIONS, valid_date
)
from backend.services.market import get_market_data
from backend.services.excel_export import create_excel_report
from backend.web.dashboard_routes import render_page

router = APIRouter()


def page_user(request, admin=False):
    user = get_current_user(request)

    if user and admin and user["role"] != "admin":
        raise HTTPException(403, "Administrator access required")

    return user


@router.get("/finance", name="finance_dashboard")
def finance_dashboard(request: Request):
    user = page_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    with engine.connect() as db:
        stats = get_finance_stats(db)

    return render_page(request, "finance.html", user, {
        "stats": jsonable_encoder(stats),
        "active": "finance"
    })


@router.get("/activity", name="activity_dashboard")
def activity_dashboard(request: Request):
    user = page_user(request, admin=True)

    if not user:
        return RedirectResponse("/login", status_code=303)

    return render_page(request, "activity.html", user, {
        "stats": get_activity_stats(),
        "active": "activity"
    })


@router.get("/security", name="security")
def security(
    request: Request,
    username: str = "",
    ip: str = "",
    status: str = "",
    date_from: str = "",
    date_to: str = ""
):
    user = page_user(request, admin=True)

    if not user:
        return RedirectResponse("/login", status_code=303)

    filters = {
        "username": username.strip()[:80],
        "ip": ip.strip()[:100],
        "status": status if status in ("SUCCESS", "FAILED") else "",
        "date_from": valid_date(date_from),
        "date_to": valid_date(date_to)
    }

    return render_page(request, "security.html", user, {
        "history": get_login_history(**filters),
        "current_ip": request.client.host if request.client else "unknown",
        "filters": filters,
        "active": "security"
    })


@router.get("/audit", name="audit_page")
def audit_page(request: Request, username: str = "", action: str = ""):
    user = page_user(request, admin=True)

    if not user:
        return RedirectResponse("/login", status_code=303)

    filters = {
        "username": username.strip()[:80],
        "action": action if action in ACTIONS else ""
    }

    return render_page(request, "audit.html", user, {
        "records": get_audit_logs(**filters),
        "actions": ACTIONS,
        "filters": filters,
        "active": "audit"
    })


@router.get("/market", name="market_dashboard")
def market_dashboard(request: Request):
    user = page_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    return render_page(request, "market.html", user, {
        "stocks": get_market_data(),
        "active": "market"
    })


@router.get("/export/excel", name="export_excel")
def export_excel(request: Request):
    user = page_user(request, admin=True)

    if not user:
        return RedirectResponse("/login", status_code=303)

    with engine.connect() as db:
        finance = get_finance_stats(db)

    output = create_excel_report(
        finance,
        get_activity_stats()
    )

    filename = "bankflow_report_" + datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S") + ".xlsx"

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
