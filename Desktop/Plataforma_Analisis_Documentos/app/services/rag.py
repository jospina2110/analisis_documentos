from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.schemas.document import DocumentQueryResponse
from app.services.embeddings import get_embedding_provider
from app.services.llm import get_llm_service

settings = get_settings()


def answer_question(
    db: Session,
    user: User,
    question: str,
    document_id: int | None = None,
    top_k: int | None = None,
) -> DocumentQueryResponse:
    embedding_provider = get_embedding_provider()
    query_embedding = embedding_provider.embed(question)
    limit = top_k or settings.rag_top_k

    stmt: Select[tuple[DocumentChunk, str]] = (
        select(DocumentChunk, Document.filename)
        .join(Document, DocumentChunk.document_id == Document.id)
        .where(Document.user_id == user.id)
        .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
        .limit(limit)
    )

    if document_id is not None:
        stmt = stmt.where(Document.id == document_id)

    rows = db.execute(stmt).all()
    if not rows:
        return DocumentQueryResponse(
            answer="No encontré contexto relevante en tus documentos para responder esa pregunta.",
            sources=[],
        )

    sources = [f"{filename}#chunk-{chunk.chunk_index}" for chunk, filename in rows]
    context_snippets = [chunk.content for chunk, _ in rows]
    context_text = "\n\n".join(context_snippets)

    llm_service = get_llm_service()
    answer = llm_service.generate_with_context(question, context_text)

    return DocumentQueryResponse(answer=answer, sources=sources)
