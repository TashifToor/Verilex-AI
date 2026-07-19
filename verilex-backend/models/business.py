"""Business database model."""

from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid

from db import Base
from core.constants import VerificationStatus


class Business(Base):
    """Business model for business verification results."""

    __tablename__ = "businesses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    business_name = Column(String(255), nullable=False)
    website_url = Column(String(500), nullable=True, index=True)
    domain_info = Column(JSONB, nullable=True)  # Domain registration, age, registrar, etc.
    ssl_info = Column(JSONB, nullable=True)  # SSL certificate details
    company_details = Column(JSONB, nullable=True)  # Company registration, address, etc.
    business_presence = Column(JSONB, nullable=True)  # Social media, reviews, etc.
    trust_score = Column(Float, default=50.0, nullable=False)
    risk_level = Column(String(50), nullable=True)  # low, medium, high, critical
    verification_status = Column(String(50), default=VerificationStatus.UNVERIFIED.value, nullable=False)
    verification_data = Column(JSONB, nullable=True)  # Full verification results
    extra_metadata = Column("metadata", JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Business(id={self.id}, business_name={self.business_name}, trust_score={self.trust_score})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "business_name": self.business_name,
            "website_url": self.website_url,
            "domain_info": self.domain_info,
            "ssl_info": self.ssl_info,
            "company_details": self.company_details,
            "business_presence": self.business_presence,
            "trust_score": self.trust_score,
            "risk_level": self.risk_level,
            "verification_status": self.verification_status,
            "verification_data": self.verification_data,
            "metadata": self.extra_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }