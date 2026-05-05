from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserCreate


def get_user_by_email(db: Session, email: str) -> User | None:
    repo = UserRepository(db)
    return repo.get_by_email(email)


def create_user(db: Session, user_in: UserCreate, hashed_password: str) -> User:
    repo = UserRepository(db)
    user = User(email=user_in.email, hashed_password=hashed_password)
    return repo.create(user)
