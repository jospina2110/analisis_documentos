import io
from pathlib import Path

from docx import Document as WordDocument
from pypdf import PdfReader
from sqlalchemy import delete

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.document import Document, DocumentChunk
from app.services.embeddings import get_embedding_provider

settings = get_settings()


def process_document(document_id: int, filename: str, content: bytes) -> None:
    db = SessionLocal()
    try:
        document = db.get(Document, document_id)
        if document is None:
            return

        extracted_text = extract_text_from_file(filename, content)
        chunks = chunk_text(extracted_text, settings.chunk_size, settings.chunk_overlap)
        embedding_provider = get_embedding_provider()
        chunk_embeddings = embedding_provider.embed_many(chunks)

        db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))
        document.extracted_text = extracted_text

        for index, (chunk, embedding) in enumerate(zip(chunks, chunk_embeddings, strict=False)):
            db.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=chunk,
                    source=f"{filename}#chunk-{index}",
                    embedding=embedding,
                )
            )

        db.commit()
    finally:
        db.close()


def extract_text_from_file(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(content))
        return "\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()

    if suffix == ".docx":
        doc = WordDocument(io.BytesIO(content))
        return "\n".join(paragraph.text.strip() for paragraph in doc.paragraphs if paragraph.text).strip()

    if suffix in {".txt", ".md"}:
        return content.decode("utf-8", errors="ignore").strip()

    raise ValueError(f"Formato no soportado: {suffix}")


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    normalized = " ".join(text.split())
    if not normalized:
        return []

    if overlap >= chunk_size:
        overlap = 0

    chunks: list[str] = []
    step = chunk_size - overlap
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break
        start += step
    return chunks
