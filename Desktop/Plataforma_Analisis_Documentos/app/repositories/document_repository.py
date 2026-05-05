from typing import Tuple

from sqlalchemy import Select, select, func
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def __init__(self, db: Session):
        super().__init__(Document, db)

    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 20) -> list[Document]:
        stmt = (
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.execute(stmt).scalars().all())

    def count_by_user(self, user_id: int) -> int:
        stmt = select(func.count()).select_from(Document).where(Document.user_id == user_id)
        return self.db.execute(stmt).scalar() or 0

    def get_by_user_and_id(self, user_id: int, document_id: int) -> Document | None:
        stmt = select(Document).where(
            Document.id == document_id,
            Document.user_id == user_id
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_chunks_by_document(self, document_id: int) -> list[DocumentChunk]:
        stmt = select(DocumentChunk).where(DocumentChunk.document_id == document_id).order_by(DocumentChunk.chunk_index)
        return list(self.db.execute(stmt).scalars().all())


document_repository = DocumentRepository