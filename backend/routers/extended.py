from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import text

from backend.database import engine
from backend.services.security import require_admin, get_current_user
from backend.web.dashboard_routes import render_page

router = APIRouter(tags=["BankFlow V4"])

TABLES = [
    "employees",
    "atms",
    "atm_operations",
    "standing_orders",
    "loan_applications",
    "loan_installments",
    "card_limits",
    "customer_notifications",
    "support_tickets",
    "support_ticket_messages",
    "exchange_rate_history",
    "transfer_beneficiaries",
]

QUERIES = {
    "branches": "SELECT * FROM v_branch_overview ORDER BY branch_id",
    "atms": "SELECT * FROM v_atm_statistics ORDER BY atm_id, currency",
    "loans": "SELECT * FROM v_loan_statistics ORDER BY loan_id",
    "support": "SELECT * FROM v_support_statistics ORDER BY client_id",
    "employees": """
        SELECT e.employee_id, e.full_name, e.position,
               b.name AS branch, e.employment_status
        FROM employees e
        JOIN branches b ON e.branch_id = b.branch_id
        ORDER BY e.employee_id
    """
}


def get_overview():
    with engine.connect() as db:
        return {
            table: db.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar()
            for table in TABLES
        }


def get_rows(section):
    with engine.connect() as db:
        return [
            dict(row)
            for row in db.execute(
                text(QUERIES[section])
            ).mappings()
        ]


@router.get("/api/v4/overview")
def overview(user=Depends(require_admin)):
    return get_overview()


@router.get("/api/v4/branches")
def branches(user=Depends(require_admin)):
    return get_rows("branches")


@router.get("/api/v4/atms")
def atms(user=Depends(require_admin)):
    return get_rows("atms")


@router.get("/api/v4/loans")
def loans(user=Depends(require_admin)):
    return get_rows("loans")


@router.get("/api/v4/support")
def support(user=Depends(require_admin)):
    return get_rows("support")


@router.get("/api/v4/employees")
def employees(user=Depends(require_admin)):
    return get_rows("employees")


@router.get("/extended", name="extended_dashboard")
def extended_dashboard(request: Request):
    user = get_current_user(request)

    if not user:
        return RedirectResponse("/login", status_code=303)

    require_admin(request)

    return render_page(
        request,
        "extended.html",
        user,
        {
            "active": "extended",
            "stats": get_overview(),
            "sections": {
                section: get_rows(section)
                for section in QUERIES
            }
        }
    )
