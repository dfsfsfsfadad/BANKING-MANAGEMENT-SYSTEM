import unittest

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import engine
from sqlalchemy import text


class BankFlowTests(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")

    def test_database(self):
        with engine.connect() as db:
            result = db.execute(
                text("SELECT current_database()")
            ).scalar()
            self.assertEqual(result, "banking_db")

    def test_tables(self):
        with engine.connect() as db:
            count = db.execute(text("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
            """)).scalar()
            self.assertGreaterEqual(count, 18)

    def test_login_page(self):
        response = self.client.get("/login")
        self.assertEqual(response.status_code, 200)

    def test_dashboard_protection(self):
        response = self.client.get(
            "/", follow_redirects=False
        )
        self.assertEqual(response.status_code, 303)

    def test_api_protection(self):
        response = self.client.get("/api/statistics")
        self.assertEqual(response.status_code, 401)

    def test_admin_protection(self):
        response = self.client.get("/clients/new")
        self.assertEqual(response.status_code, 401)

    def test_swagger(self):
        response = self.client.get("/docs")
        self.assertEqual(response.status_code, 200)

    def test_static(self):
        response = self.client.get("/static/style.css")
        self.assertEqual(response.status_code, 200)

    def test_csrf(self):
        response = self.client.post("/login", data={
            "username": "test",
            "password": "invalid",
            "csrf_token": "invalid"
        })
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
