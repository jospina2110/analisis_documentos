from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UploadResponse(BaseModel):
    message: str
    filename: str
    document_id: int
    status: str


class DocumentListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    created_at: datetime


class DocumentListResponse(BaseModel):
    items: list[DocumentListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class DocumentQueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_id: int | None = Field(default=None, gt=0)
    top_k: int | None = Field(default=None, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def validate_question_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("La pregunta no puede estar vacía")
        return v.strip()


class DocumentQueryResponse(BaseModel):
    answer: str
    sources: list[str]

