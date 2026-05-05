from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentListResponse, DocumentQueryRequest, DocumentQueryResponse, UploadResponse
from app.services.cache import response_cache
from app.services.document_processor import process_document
from app.services.rag import answer_question

router = APIRouter(tags=["Documentos"])
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UploadResponse:
    filename = file.filename or "documento_sin_nombre.txt"
    extension = f".{filename.rsplit('.', 1)[-1].lower()}" if "." in filename else ""
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato no soportado. Usa: .pdf, .docx, .txt o .md",
        )
    file_content = await file.read()
    if not file_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo está vacío",
        )
    document = Document(user_id=current_user.id, filename=filename, extracted_text="")
    db.add(document)
    db.commit()
    db.refresh(document)

    background_tasks.add_task(process_document, document.id, filename, file_content)
    return UploadResponse(
        message="Documento recibido y en proceso de indexación vectorial",
        filename=filename,
        document_id=document.id,
        status="processing",
    )


@router.post("/query", response_model=DocumentQueryResponse)
async def query_documents(
    payload: DocumentQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentQueryResponse:
    cache_key = (
        f"{current_user.id}:{payload.document_id}:{payload.top_k}:{payload.question.strip().lower()}"
    )
    cached = response_cache.get(cache_key)
    if cached:
        return cached
    response = answer_question(
        db=db,
        user=current_user,
        question=payload.question,
        document_id=payload.document_id,
        top_k=payload.top_k,
    )

    if response.sources:
        response_cache.set(cache_key, response)
    return response


@router.get("/list", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1, description="Número de página"),
    page_size: int = Query(20, ge=1, le=100, description="Elementos por página"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentListResponse:
    repo = DocumentRepository(db)
    skip = (page - 1) * page_size

    documents = repo.get_by_user(current_user.id, skip=skip, limit=page_size)
    total = repo.count_by_user(current_user.id)
    total_pages = (total + page_size - 1) // page_size

    return DocumentListResponse(
        items=documents,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    repo = DocumentRepository(db)
    document = repo.get_by_user_and_id(current_user.id, document_id)

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado",
        )

    repo.delete(document_id)

