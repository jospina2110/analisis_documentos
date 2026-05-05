import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.user import User
from app.core.security import get_password_hash


client = TestClient(app)


def test_register_user_success(db_session):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "Test1234"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert data["is_active"] is True


def test_register_user_duplicate_email(db_session):
    user = User(
        email="existing@example.com",
        hashed_password=get_password_hash("Test1234"),
    )
    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/register",
        json={"email": "existing@example.com", "password": "Test1234"},
    )
    assert response.status_code == 409
    assert "ya existe" in response.json()["detail"].lower()


def test_register_user_invalid_email():
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "Test1234"},
    )
    assert response.status_code == 422


def test_register_user_weak_password():
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "weak"},
    )
    assert response.status_code == 422


def test_login_success(db_session):
    user = User(
        email="login@example.com",
        hashed_password=get_password_hash("Test1234"),
    )
    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "Test1234"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(db_session):
    user = User(
        email="user@example.com",
        hashed_password=get_password_hash("Correct123"),
    )
    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "WrongPassword"},
    )
    assert response.status_code == 401
    assert "inválidos" in response.json()["detail"].lower()


def test_login_nonexistent_user():
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "Test1234"},
    )
    assert response.status_code == 401