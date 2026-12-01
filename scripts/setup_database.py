import argparse
from pathlib import Path

import sqlparse
from sqlalchemy import inspect
from backend.database import engine

parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument("--fresh", action="store_true")
mode.add_argument("--upgrade", action="store_true")
args = parser.parse_args()

folder = Path("database/postgresql")

with engine.begin() as conn:
    tables = set(inspect(conn).get_table_names())

    if args.fresh:
        if tables:
            raise SystemExit("Database is not empty.")
        start = 1
    else:
        required = {"clients", "accounts", "branches",
                    "loans", "cards", "staff_users"}

        if not required.issubset(tables):
            raise SystemExit("Base schema is missing.")
        start = 7

    for path in sorted(folder.glob("*.sql")):
        number = int(path.name.split("_")[0])

        if not start <= number <= 12:
            continue

        sql = path.read_text(encoding="utf-8-sig")

        for statement in sqlparse.split(sql):
            clean = sqlparse.format(
                statement, strip_comments=True
            ).strip().rstrip(";").strip()

            if not clean or clean.upper() in ("BEGIN", "COMMIT"):
                continue

            conn.exec_driver_sql(statement)

        print(f"OK: {path.name}")

    print("TABLES:", len(inspect(conn).get_table_names()))

print("Database installation completed.")
