import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.user import User
from app.core.security import get_password_hash, create_access_token


@pytest.fixture
def auth_headers(db_session):
    user = User(
        email="auth@example.com",
        hashed_password=get_password_hash("Test1234"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = create_access_token(subject=user.email)
    return {"Authorization": f"Bearer {token}"}


def test_upload_document_success(db_session, auth_headers):
    file_content = b"%PDF-1.4 test content"

    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert "document_id" in data
    assert data["status"] == "processing"


def test_upload_document_unsupported_format(db_session, auth_headers):
    file_content = b"test content"

    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.xyz", io.BytesIO(file_content), "application/xyz")},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "soportado" in response.json()["detail"].lower()


def test_upload_document_without_auth():
    file_content = b"test content"

    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")},
    )
    assert response.status_code == 401


def test_query_document_success(db_session, auth_headers):
    from app.models.document import Document

    user = db_session.query(User).filter(User.email == "auth@example.com").first()
    doc = Document(user_id=user.id, filename="test.pdf", extracted_text="test content")
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    response = client.post(
        "/api/v1/documents/query",
        json={"question": "¿Qué contiene el documento?"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data


def test_query_document_empty_question(db_session, auth_headers):
    response = client.post(
        "/api/v1/documents/query",
        json={"question": ""},
        headers=auth_headers,
    )
    assert response.status_code == 422


client = TestClient(app)