import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.database import engine
from backend.routers import statistics
from backend.services.security import require_user
from backend.web.auth_routes import router as auth_router
from backend.web.dashboard_routes import router as dashboard_router

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="BankFlow API",
    description="Banking Management System REST API",
    version="4.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    session_cookie="bankflow_session",
    same_site="lax",
    max_age=3600,
    https_only=False
)

app.mount(
    "/static",
    StaticFiles(directory=str(ROOT / "backend/static")),
    name="static"
)

app.include_router(auth_router)
app.include_router(dashboard_router)

app.include_router(
    statistics.router,
    dependencies=[Depends(require_user)]
)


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
        raise HTTPException(503, "Database connection failed")
from backend.web.extra_routes import router as extra_router

app.include_router(extra_router)

from backend.web.operations_routes import router as operations_router
app.include_router(operations_router)


from backend.routers import extended
app.include_router(extended.router)
