"""Chat database model."""

from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid

from db import Base
from core.constants import ChatMessageType


class Chat(Base):
    """Chat model for legal assistant conversations."""

    __tablename__ = "chats"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    session_id = Column(UUID(as_uuid=True), default=uuid.uuid4, nullable=False, index=True)
    message_type = Column(String(50), default=ChatMessageType.USER.value, nullable=False)
    user_message = Column(Text, nullable=False)
    assistant_response = Column(Text, nullable=True)
    context = Column(JSONB, nullable=True)  # Context for the conversation
    extra_metadata = Column("metadata", JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self) -> str:
        return f"<Chat(id={self.id}, session_id={self.session_id}, message_type={self.message_type})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "document_id": str(self.document_id) if self.document_id else None,
            "session_id": str(self.session_id),
            "message_type": self.message_type,
            "user_message": self.user_message,
            "assistant_response": self.assistant_response,
            "context": self.context,
            "metadata": self.extra_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }