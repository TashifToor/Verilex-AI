"""Document Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from core.constants import DocumentType


class DocumentBase(BaseModel):
    """Base document schema."""

    filename: str = Field(..., max_length=255)
    document_type: Optional[str] = None


class DocumentCreate(DocumentBase):
    """Document creation schema."""

    pass


class DocumentResponse(DocumentBase):
    """Document response schema."""

    id: str
    user_id: str
    file_path: str
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentDetailResponse(DocumentResponse):
    """Detailed document response schema."""

    content: Optional[str] = None
    metadata: Optional[dict] = None


class DocumentListResponse(BaseModel):
    """Document list response schema."""

    total: int
    page: int
    page_size: int
    items: list[DocumentResponse]


class DocumentUploadResponse(BaseModel):
    """Document upload response schema."""

    id: str
    filename: str
    file_size: int
    file_type: str
    upload_status: str = "success"
    message: str
