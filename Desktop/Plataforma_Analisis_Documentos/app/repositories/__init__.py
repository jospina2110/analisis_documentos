from app.repositories.base import BaseRepository
from app.repositories.user_repository import UserRepository, user_repository
from app.repositories.document_repository import DocumentRepository, document_repository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "user_repository",
    "DocumentRepository",
    "document_repository",
]