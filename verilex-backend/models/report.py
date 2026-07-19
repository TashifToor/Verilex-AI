"""Report database model."""

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid

from db import Base
from core.constants import RiskLevel, ReportStatus


class Report(Base):
    """Report model for generated analysis reports."""

    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    report_type = Column(String(100), nullable=True)  # contract, scam, business, document, etc.
    status = Column(String(50), default=ReportStatus.PENDING.value, nullable=False)
    executive_summary = Column(Text, nullable=True)
    findings = Column(JSONB, nullable=True)
    evidence = Column(JSONB, nullable=True)
    recommendations = Column(Text, nullable=True)
    risk_level = Column(String(50), default=RiskLevel.MEDIUM.value, nullable=False)
    overall_risk_score = Column(Float, default=50.0, nullable=False)
    confidence_score = Column(Float, default=0.7, nullable=False)
    priority = Column(String(50), nullable=True)  # low, medium, high, critical
    report_data = Column(JSONB, nullable=True)  # Full structured report
    extra_metadata = Column("metadata", JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, report_type={self.report_type}, status={self.status})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "document_id": str(self.document_id) if self.document_id else None,
            "report_type": self.report_type,
            "status": self.status,
            "executive_summary": self.executive_summary,
            "findings": self.findings,
            "evidence": self.evidence,
            "recommendations": self.recommendations,
            "risk_level": self.risk_level,
            "overall_risk_score": self.overall_risk_score,
            "confidence_score": self.confidence_score,
            "priority": self.priority,
            "report_data": self.report_data,
            "metadata": self.extra_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }