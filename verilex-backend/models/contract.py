"""Contract database model."""

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid

from db import Base
from core.constants import RiskLevel


class Contract(Base):
    """Contract model for contract analysis results."""

    __tablename__ = "contracts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    contract_type = Column(String(100), nullable=True)  # employment, nda, rental, etc.
    title = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)
    hidden_clauses = Column(Text, nullable=True)
    missing_clauses = Column(Text, nullable=True)
    risk_score = Column(Float, default=50.0, nullable=False)
    risk_level = Column(String(50), default=RiskLevel.MEDIUM.value, nullable=False)
    suggestions = Column(Text, nullable=True)
    analysis_result = Column(JSONB, nullable=True)  # Full analysis data
    extra_metadata = Column("metadata", JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Contract(id={self.id}, contract_type={self.contract_type}, risk_level={self.risk_level})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "document_id": str(self.document_id) if self.document_id else None,
            "contract_type": self.contract_type,
            "title": self.title,
            "summary": self.summary,
            "hidden_clauses": self.hidden_clauses,
            "missing_clauses": self.missing_clauses,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "suggestions": self.suggestions,
            "analysis_result": self.analysis_result,
            "metadata": self.extra_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }