# BankFlow v4.0

Banking Management System - CASE 06

## Project overview

Educational banking management system built with FastAPI and PostgreSQL.

## Database statistics

| Component | Quantity |
|---|---:|
| PostgreSQL tables | 30 |
| Demo records | 5554 |
| Analytical views | 5 |
| Additional functions | 4 |
| Additional triggers | 2 |
| Bank branches | 4 |
| Extended API endpoints | 6 |

## Technology stack

- Python
- FastAPI
- PostgreSQL
- pgAdmin 4
- SQLAlchemy
- Jinja2
- HTML / CSS / JavaScript
- Swagger UI

## Features

- Client management
- Bank accounts and cards
- Transactions and transfers
- Loans and deposits
- Employees and branches
- ATM operations
- Scheduled payments
- Card limits
- Loan applications
- Customer notifications
- Support tickets
- Currency exchange history
- Financial analytics
- Authentication and audit logs
- Excel export

## Database architecture

[ER Diagram](docs/erd_v4.md)

## Installation

1. Install Python, PostgreSQL and pgAdmin 4.
2. Open the project folder in PowerShell.
3. Create a virtual environment.

       python -m venv .venv

4. Activate the virtual environment.

       .\.venv\Scripts\Activate.ps1

5. Install dependencies.

       python -m pip install -r requirements.txt

6. Create an empty PostgreSQL database named banking_db.
7. Copy .env.example to .env.
8. Configure database credentials and SESSION_SECRET.
9. Initialize the empty database.

       python -m scripts.setup_database --fresh

10. Create an administrator.

        python -m backend.create_admin

11. Start the server.

        python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001

## Application URLs

- Website: http://127.0.0.1:8001
- Extended dashboard: http://127.0.0.1:8001/extended
- Swagger: http://127.0.0.1:8001/docs
- Health: http://127.0.0.1:8001/health

## Extended API

Administrator authentication required.

- GET /api/v4/overview
- GET /api/v4/branches
- GET /api/v4/atms
- GET /api/v4/loans
- GET /api/v4/support
- GET /api/v4/employees

## Disclaimer

Educational project. Synthetic demonstration data only.
Not intended for production banking.
Never commit .env or real credentials.
