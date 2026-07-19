"""Contract Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ContractBase(BaseModel):
    """Base contract schema."""

    contract_type: Optional[str] = None
    title: Optional[str] = None


class ContractAnalysisRequest(BaseModel):
    """Contract analysis request schema."""

    document_id: str
    contract_type: Optional[str] = None


class ContractResponse(ContractBase):
    """Contract response schema."""

    id: str
    user_id: str
    document_id: Optional[str] = None
    summary: Optional[str] = None
    hidden_clauses: Optional[str] = None
    missing_clauses: Optional[str] = None
    risk_score: float
    risk_level: str
    suggestions: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContractDetailResponse(ContractResponse):
    """Detailed contract response schema."""

    analysis_result: Optional[dict] = None
    metadata: Optional[dict] = None


class ContractListResponse(BaseModel):
    """Contract list response schema."""

    total: int
    page: int
    page_size: int
    items: list[ContractResponse]


class ContractAnalysisResponse(BaseModel):
    """Contract analysis response schema."""

    id: str
    status: str = "completed"
    contract_type: str
    title: Optional[str] = None
    summary: str
    hidden_clauses: list[str]
    missing_clauses: list[str]
    risk_score: float
    risk_level: str
    suggestions: list[str]
    analysis_time_ms: int
