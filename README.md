# BankFlow v3.0

Banking Management System - CASE 06.

Educational banking management system using FastAPI and PostgreSQL.

## Technology Stack

- Python 3.12
- FastAPI
- PostgreSQL
- pgAdmin 4
- SQLAlchemy
- Jinja2
- HTML / CSS / JavaScript
- Chart.js
- OpenPyXL
- Swagger UI

## Features

- Administrator and staff authentication
- Client management (CRUD)
- Accounts and bank cards
- Transactions and atomic demo transfers
- Loans and deposits
- Payments and branches
- Financial analytics
- Employee activity
- Login history and security
- Audit log
- Stock market dashboard
- Excel export
- REST API

## Installation

1. Install Python 3.12, PostgreSQL and pgAdmin 4.
2. Open the project folder in VS Code.
3. Create a virtual environment:

   python -m venv .venv

4. Activate it in PowerShell:

   .\.venv\Scripts\Activate.ps1

5. Install dependencies:

   python -m pip install -r requirements.txt

6. Create an empty PostgreSQL database named banking_db.
7. Open pgAdmin Query Tool and execute the SQL files
   from database/postgresql in numerical order (01-06).
8. Copy .env.example to .env.
9. Configure PostgreSQL credentials.
10. Generate a random session secret:

    python -c "import secrets; print(secrets.token_hex(32))"

11. Put the generated value into SESSION_SECRET in .env.
12. Create an administrator:

    python -m backend.create_admin

13. Run START_WINDOWS.bat or execute:

    python -m uvicorn backend.main:app --port 8002

## URLs

- Website: http://127.0.0.1:8002
- Swagger: http://127.0.0.1:8002/docs
- Health: http://127.0.0.1:8002/health

## Testing

    python -m unittest discover -s tests -p test_fastapi.py -v

## Project Structure

- backend/ - FastAPI application
- backend/services/ - Business logic
- backend/routers/ - REST API
- backend/web/ - Web routes
- backend/templates/ - HTML templates
- backend/static/ - Static resources
- database/postgresql/ - PostgreSQL schema and demo data
- tests/ - Automated tests
- docs/ - Project documentation
- presentation/ - Project presentation
- legacy/ - Archived Flask and SQLite implementation

## Disclaimer

Educational project. Fictional data only.
Not intended for production banking or real financial operations.
Never commit the .env file.
