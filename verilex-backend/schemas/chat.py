"""Chat Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ChatMessageRequest(BaseModel):
    """Chat message request schema."""

    message: str = Field(..., min_length=1, max_length=5000)
    document_id: Optional[str] = None
    session_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    """Chat message response schema."""

    id: str
    user_message: str
    assistant_response: str
    message_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    """Chat history response schema."""

    session_id: str
    messages: list[ChatMessageResponse]
    total_messages: int


class ChatSessionResponse(BaseModel):
    """Chat session response schema."""

    session_id: str
    document_id: Optional[str] = None
    created_at: datetime
    last_message_at: datetime
    message_count: int


class ChatSessionListResponse(BaseModel):
    """Chat session list response schema."""

    total: int
    page: int
    page_size: int
    items: list[ChatSessionResponse]


class LegalQuestionRequest(BaseModel):
    """Legal question request schema."""

    question: str = Field(..., min_length=1, max_length=5000)
    context: Optional[dict] = None
    document_id: Optional[str] = None


class LegalAnswerResponse(BaseModel):
    """Legal answer response schema."""

    answer: str
    confidence_score: float
    sources: list[str] = []
    disclaimer: str = "This is informational only and not legal advice"
    follow_up_questions: list[str] = []
