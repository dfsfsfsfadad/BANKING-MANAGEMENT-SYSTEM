from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from backend.routers import statistics
from backend.database import engine

app = FastAPI(
    title="BankFlow API",
    description="Banking Management System REST API",
    version="1.0.0"
)


@app.get("/", tags=["System"])
def home():
    return {
        "project": "BankFlow",
        "backend": "FastAPI",
        "database": "PostgreSQL",
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health():
    try:
        with engine.connect() as connection:
            database = connection.execute(
                text("SELECT current_database()")
            ).scalar()

        return {
            "status": "success",
            "database": database,
            "connection": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
app.include_router(statistics.router)