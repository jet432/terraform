import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.config import Settings


@pytest.fixture
def client() -> TestClient:
    app = create_app(
        Settings(
            app_name="Test API",
            jwt_secret="test-secret",
            token_expiry_minutes=60,
            database_mode="memory",
            mongo_uri="mongodb://localhost:27017",
            mongo_db_name="test_db",
            cors_origins=["http://localhost:5173"],
        )
    )
    with TestClient(app) as test_client:
        yield test_client


def create_user(client: TestClient, *, email: str, password: str, role: str, token: str | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = client.post(
        "/auth/register",
        json={"email": email, "password": password, "role": role, "managed_team_ids": [], "metadata": {}},
        headers=headers,
    )
    return {"status_code": response.status_code, "body": response.json() if response.content else {}}


def login_user(client: TestClient, *, email: str, password: str) -> dict:
    response = client.post("/auth/login", json={"email": email, "password": password})
    return {"status_code": response.status_code, "body": response.json() if response.content else {}}
