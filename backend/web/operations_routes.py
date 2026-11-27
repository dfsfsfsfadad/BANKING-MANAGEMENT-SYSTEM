import secrets

from fastapi import APIRouter, Request, Form, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError

from backend.services.security import require_admin
from backend.services.clients import (
    get_branches, get_client, create_client,
    update_client, delete_client
)
from backend.services.transfers import (
    get_accounts, create_transfer
)
from backend.web.dashboard_routes import render_page

router = APIRouter()


def check_csrf(request, token):
    expected = request.session.get("csrf_token", "")
    if not expected or not secrets.compare_digest(expected, token):
        raise HTTPException(403, "CSRF validation failed")


def notify(request, message, category="success"):
    request.session["flash"] = [[category, message]]


def redirect(section):
    return RedirectResponse(
        "/data/" + section, status_code=303
    )


def client_page(request, user, client=None, values=None):
    return render_page(request, "client_form.html", user, {
        "client": client,
        "branches": get_branches(),
        "form": values or {},
        "active": "clients"
    })


@router.get("/clients/new", name="client_new")
def client_new(request: Request, user=Depends(require_admin)):
    return client_page(request, user)


@router.post("/clients/new")
def client_create_submit(
    request: Request,
    full_name: str = Form(...),
    iin: str = Form(...),
    branch_id: str = Form(...),
    csrf_token: str = Form(...),
    phone: str = Form(""),
    email: str = Form(""),
    user=Depends(require_admin)
):
    check_csrf(request, csrf_token)

    values = dict(
        full_name=full_name, iin=iin,
        branch_id=branch_id, phone=phone, email=email
    )

    try:
        create_client(values, user["username"])
        notify(request, "Client created successfully")
        return redirect("clients")
    except ValueError as error:
        notify(request, str(error), "error")
    except IntegrityError:
        notify(request, "Duplicate data or invalid branch", "error")

    return client_page(request, user, values=values)


@router.get("/clients/{client_id}/edit", name="client_edit")
def client_edit(
    request: Request,
    client_id: int,
    user=Depends(require_admin)
):
    client = get_client(client_id)

    if not client:
        raise HTTPException(404, "Client not found")

    return client_page(request, user, client)


@router.post("/clients/{client_id}/edit")
def client_update_submit(
    request: Request,
    client_id: int,
    full_name: str = Form(...),
    iin: str = Form(...),
    branch_id: str = Form(...),
    csrf_token: str = Form(...),
    phone: str = Form(""),
    email: str = Form(""),
    user=Depends(require_admin)
):
    check_csrf(request, csrf_token)

    client = get_client(client_id)
    if not client:
        raise HTTPException(404, "Client not found")

    values = dict(
        full_name=full_name, iin=iin,
        branch_id=branch_id, phone=phone, email=email
    )

    try:
        update_client(client_id, values, user["username"])
        notify(request, "Client updated successfully")
        return redirect("clients")
    except ValueError as error:
        notify(request, str(error), "error")
    except IntegrityError:
        notify(request, "Duplicate data or invalid branch", "error")

    return client_page(request, user, client, values)


@router.post("/clients/{client_id}/delete", name="client_delete")
def client_delete(
    request: Request,
    client_id: int,
    csrf_token: str = Form(...),
    user=Depends(require_admin)
):
    check_csrf(request, csrf_token)

    try:
        delete_client(client_id, user["username"])
        notify(request, "Client deleted successfully")
    except ValueError as error:
        notify(request, str(error), "error")
    except IntegrityError:
        notify(request, "Client has linked banking records", "error")

    return redirect("clients")


@router.get("/transfers/new", name="transfer_new")
def transfer_new(request: Request, user=Depends(require_admin)):
    return render_page(request, "transfer_form.html", user, {
        "accounts": get_accounts(),
        "active": "transfers"
    })


@router.post("/transfers/new")
def transfer_submit(
    request: Request,
    source: str = Form(...),
    target: str = Form(...),
    amount: str = Form(...),
    csrf_token: str = Form(...),
    user=Depends(require_admin)
):
    check_csrf(request, csrf_token)

    try:
        transfer_id = create_transfer(
            source, target, amount, user["username"]
        )
        notify(request, f"Demo transfer #{transfer_id} completed")
        return redirect("transfers")
    except ValueError as error:
        notify(request, str(error), "error")
    except IntegrityError:
        notify(request, "Transfer rejected by database", "error")

    return render_page(request, "transfer_form.html", user, {
        "accounts": get_accounts(),
        "active": "transfers"
    })
