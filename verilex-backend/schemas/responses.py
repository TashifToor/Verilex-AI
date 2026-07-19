"""Common response schemas."""

from pydantic import BaseModel, Field
from typing import Optional, Generic, TypeVar, Any
from datetime import datetime


T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    """Generic success response schema."""

    success: bool = True
    message: str
    data: Optional[T] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Error response schema."""

    success: bool = False
    error_code: str
    message: str
    details: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response schema."""

    success: bool = True
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[T]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheckResponse(BaseModel):
    """Health check response schema."""

    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    database: str = "connected"
    redis: str = "connected"


class MessageResponse(BaseModel):
    """Simple message response schema."""

    message: str
    status: str = "success"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ValidationErrorDetail(BaseModel):
    """Validation error detail schema."""

    field: str
    message: str
    value: Optional[Any] = None


class ValidationErrorResponse(BaseModel):
    """Validation error response schema."""

    success: bool = False
    error_code: str = "VALIDATION_ERROR"
    message: str = "Validation failed"
    errors: list[ValidationErrorDetail]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PaginationParams(BaseModel):
    """Pagination parameters schema."""

    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
    sort_by: Optional[str] = None
    sort_order: Optional[str] = "asc"  # asc or desc
