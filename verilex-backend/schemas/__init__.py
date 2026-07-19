"""Pydantic schemas."""

from schemas.user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserDetailResponse,
    UserListResponse,
)
from schemas.auth import (
    LoginRequest,
    SignupRequest,
    TokenResponse,
    LoginResponse,
    RefreshTokenRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ChangePasswordRequest,
    VerifyEmailRequest,
    EmailVerificationResponse,
)
from schemas.document import (
    DocumentBase,
    DocumentCreate,
    DocumentResponse,
    DocumentDetailResponse,
    DocumentListResponse,
    DocumentUploadResponse,
)
from schemas.contract import (
    ContractBase,
    ContractAnalysisRequest,
    ContractResponse,
    ContractDetailResponse,
    ContractListResponse,
    ContractAnalysisResponse,
)
from schemas.report import (
    ReportBase,
    ReportResponse,
    ReportDetailResponse,
    ReportListResponse,
    ReportGenerationRequest,
    ReportExportRequest,
    ReportExportResponse,
)
from schemas.business import (
    BusinessBase,
    BusinessVerificationRequest,
    BusinessResponse,
    BusinessDetailResponse,
    BusinessListResponse,
    BusinessVerificationResponse,
    DomainInfo,
    SSLInfo,
)
from schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    ChatHistoryResponse,
    ChatSessionResponse,
    ChatSessionListResponse,
    LegalQuestionRequest,
    LegalAnswerResponse,
)
from schemas.responses import (
    SuccessResponse,
    ErrorResponse,
    PaginatedResponse,
    HealthCheckResponse,
    MessageResponse,
    ValidationErrorDetail,
    ValidationErrorResponse,
    PaginationParams,
)

__all__ = [
    # User
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserDetailResponse",
    "UserListResponse",
    # Auth
    "LoginRequest",
    "SignupRequest",
    "TokenResponse",
    "LoginResponse",
    "RefreshTokenRequest",
    "ForgotPasswordRequest",
    "ResetPasswordRequest",
    "ChangePasswordRequest",
    "VerifyEmailRequest",
    "EmailVerificationResponse",
    # Document
    "DocumentBase",
    "DocumentCreate",
    "DocumentResponse",
    "DocumentDetailResponse",
    "DocumentListResponse",
    "DocumentUploadResponse",
    # Contract
    "ContractBase",
    "ContractAnalysisRequest",
    "ContractResponse",
    "ContractDetailResponse",
    "ContractListResponse",
    "ContractAnalysisResponse",
    # Report
    "ReportBase",
    "ReportResponse",
    "ReportDetailResponse",
    "ReportListResponse",
    "ReportGenerationRequest",
    "ReportExportRequest",
    "ReportExportResponse",
    # Business
    "BusinessBase",
    "BusinessVerificationRequest",
    "BusinessResponse",
    "BusinessDetailResponse",
    "BusinessListResponse",
    "BusinessVerificationResponse",
    "DomainInfo",
    "SSLInfo",
    # Chat
    "ChatMessageRequest",
    "ChatMessageResponse",
    "ChatHistoryResponse",
    "ChatSessionResponse",
    "ChatSessionListResponse",
    "LegalQuestionRequest",
    "LegalAnswerResponse",
    # Responses
    "SuccessResponse",
    "ErrorResponse",
    "PaginatedResponse",
    "HealthCheckResponse",
    "MessageResponse",
    "ValidationErrorDetail",
    "ValidationErrorResponse",
    "PaginationParams",
]
