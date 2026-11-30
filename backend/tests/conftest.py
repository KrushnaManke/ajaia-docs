import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    application = create_app("sqlite://")
    with TestClient(application) as test_client:
        yield test_client


def login(client: TestClient, email: str) -> TestClient:
    response = client.post("/auth/login", json={"email": email, "password": "password"})
    assert response.status_code == 200
    return client
