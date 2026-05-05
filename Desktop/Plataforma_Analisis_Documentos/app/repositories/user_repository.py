from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_email_with_password(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_active_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        stmt = select(User).where(User.is_active == True).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())


user_repository = UserRepository