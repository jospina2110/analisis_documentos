import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.user import User
from app.core.security import get_password_hash, create_access_token


client = TestClient(app)


@pytest.fixture
def auth_token(db_session):
    user = User(email="integration@example.com", hashed_password=get_password_hash("Test1234"))
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = create_access_token(subject=user.email)
    return token


@pytest.fixture
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_and_login_flow(db_session):
    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": "flow@example.com", "password": "Test1234"},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "flow@example.com", "password": "Test1234"},
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_protected_endpoint_without_token():
    response = client.get("/api/v1/documents/list")
    assert response.status_code == 401


def test_protected_endpoint_with_token(auth_headers):
    response = client.get("/api/v1/documents/list", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data


def test_upload_requires_file(auth_headers):
    response = client.post("/api/v1/documents/upload", headers=auth_headers)
    assert response.status_code == 422


def test_query_requires_question(auth_headers):
    response = client.post(
        "/api/v1/documents/query",
        headers=auth_headers,
        json={"question": ""},
    )
    assert response.status_code == 422