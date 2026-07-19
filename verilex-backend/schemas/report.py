"""Report Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ReportBase(BaseModel):
    """Base report schema."""

    report_type: str
    status: Optional[str] = "pending"


class ReportResponse(ReportBase):
    """Report response schema."""

    id: str
    user_id: str
    document_id: Optional[str] = None
    executive_summary: Optional[str] = None
    risk_level: str
    overall_risk_score: float
    confidence_score: float
    priority: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReportDetailResponse(ReportResponse):
    """Detailed report response schema."""

    findings: Optional[dict] = None
    evidence: Optional[dict] = None
    recommendations: Optional[str] = None
    report_data: Optional[dict] = None
    metadata: Optional[dict] = None


class ReportListResponse(BaseModel):
    """Report list response schema."""

    total: int
    page: int
    page_size: int
    items: list[ReportResponse]


class ReportGenerationRequest(BaseModel):
    """Report generation request schema."""

    document_id: str
    report_type: str
    include_recommendations: bool = True


class ReportExportRequest(BaseModel):
    """Report export request schema."""

    report_id: str
    format: str = "pdf"  # pdf, json, docx


class ReportExportResponse(BaseModel):
    """Report export response schema."""

    download_url: str
    format: str
    file_size: int
    expires_in: int  # seconds
