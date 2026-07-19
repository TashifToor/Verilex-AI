"""Risk History database model."""

from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from datetime import datetime
import uuid

from db import Base


class RiskHistory(Base):
    """RiskHistory model for tracking risk assessments over time."""

    __tablename__ = "risk_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    risk_type = Column(String(100), nullable=False)  # contract, scam, business, document, etc.
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String(50), nullable=True)  # low, medium, high, critical
    findings = Column(JSON, nullable=True)  # Key findings from analysis
    agent_results = Column(JSON, nullable=True)  # Results from individual agents
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self) -> str:
        return f"<RiskHistory(id={self.id}, risk_type={self.risk_type}, risk_score={self.risk_score})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "document_id": str(self.document_id) if self.document_id else None,
            "risk_type": self.risk_type,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "findings": self.findings,
            "agent_results": self.agent_results,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
