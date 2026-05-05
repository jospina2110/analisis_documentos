import secrets
from typing import Any

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
)
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import Token, UserCreate, UserLogin, UserRead
from app.services.auth import create_user, get_user_by_email
from app.services import google_oauth

router = APIRouter(tags=["Autenticación"])

settings = get_settings()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise ConflictError(resource="Usuario", field="email")

    user = create_user(db, payload, get_password_hash(payload.password))
    return UserRead(id=user.id, email=user.email, is_active=user.is_active)


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> Token:
    user = get_user_by_email(db, payload.email)
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise UnauthorizedError(message="Email o password inválidos")

    token = create_access_token(subject=user.email)
    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead(id=current_user.id, email=current_user.email, is_active=current_user.is_active)


@router.get("/google/login")
def google_login() -> dict[str, Any]:
    state = secrets.token_urlsafe(32)
    auth_url = google_oauth.get_google_auth_url(state)
    return {"auth_url": auth_url, "state": state}


@router.get("/google/callback", response_model=Token)
async def google_callback(
    code: str = Query(...),
    db: Session = Depends(get_db),
) -> Token:
    token_data = await google_oauth.exchange_code_for_token(code)
    user_info = await google_oauth.get_google_userinfo(token_data["access_token"])

    user = get_user_by_email(db, user_info["email"])
    if user is None:
        user = create_user(
            db,
            UserCreate(email=user_info["email"], password=""),
            get_password_hash(secrets.token_urlsafe(32)),
        )

    access_token = create_access_token(subject=user.email)
    return Token(access_token=access_token)
