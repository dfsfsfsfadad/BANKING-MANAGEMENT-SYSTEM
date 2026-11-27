from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.database import get_db

router = APIRouter(
    prefix="/api",
    tags=["BankFlow Statistics"]
)


@router.get("/statistics")
def statistics(db: Session = Depends(get_db)):
    tables = [
        "clients",
        "accounts",
        "cards",
        "transactions",
        "transfers",
        "loans",
        "deposits",
        "payments",
        "branches"
    ]

    return {
        table: db.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar()
        for table in tables
    }


@router.get("/branches")
def branches(db: Session = Depends(get_db)):
    rows = db.execute(text(
        "SELECT branch_id, name, city, address "
        "FROM branches ORDER BY branch_id"
    )).mappings().all()

    return [dict(row) for row in rows]


@router.get("/currencies")
def currencies(db: Session = Depends(get_db)):
    rows = db.execute(text(
        "SELECT currency_id, code, name, symbol "
        "FROM currencies ORDER BY currency_id"
    )).mappings().all()

    return [dict(row) for row in rows]
