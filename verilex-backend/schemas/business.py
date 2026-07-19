"""Business Pydantic schemas."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime


class BusinessBase(BaseModel):
    """Base business schema."""

    business_name: str = Field(..., max_length=255)
    website_url: Optional[str] = None


class BusinessVerificationRequest(BaseModel):
    """Business verification request schema."""

    business_name: str = Field(..., max_length=255)
    website_url: Optional[str] = None


class BusinessResponse(BusinessBase):
    """Business response schema."""

    id: str
    user_id: str
    trust_score: float
    risk_level: Optional[str] = None
    verification_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BusinessDetailResponse(BusinessResponse):
    """Detailed business response schema."""

    domain_info: Optional[dict] = None
    ssl_info: Optional[dict] = None
    company_details: Optional[dict] = None
    business_presence: Optional[dict] = None
    verification_data: Optional[dict] = None
    metadata: Optional[dict] = None


class BusinessListResponse(BaseModel):
    """Business list response schema."""

    total: int
    page: int
    page_size: int
    items: list[BusinessResponse]


class BusinessVerificationResponse(BaseModel):
    """Business verification response schema."""

    id: str
    business_name: str
    website_url: Optional[str] = None
    trust_score: float
    risk_level: str
    verification_status: str
    domain_info: dict
    ssl_info: dict
    company_details: dict
    verification_time_ms: int


class DomainInfo(BaseModel):
    """Domain information schema."""

    domain: str
    registrar: str
    registration_date: Optional[str] = None
    expiration_date: Optional[str] = None
    age_days: int
    is_valid: bool


class SSLInfo(BaseModel):
    """SSL certificate information schema."""

    is_valid: bool
    issuer: Optional[str] = None
    subject: Optional[str] = None
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    certificate_chain_valid: bool
