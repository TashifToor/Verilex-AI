"""Core module containing configuration, security, and exceptions."""

from core.config import settings, get_settings
from core.security import PasswordManager, TokenManager, SecurityUtils
from core.exceptions import (
    VeriLexException,
    AuthenticationException,
    AuthorizationException,
    ValidationException,
    ResourceNotFoundException,
    DuplicateResourceException,
    FileUploadException,
    ProcessingException,
    LLMException,
    DatabaseException,
    RateLimitException,
    InvalidConfigurationException,
)
from core.constants import (
    UserRole,
    DocumentType,
    RiskLevel,
    AnalysisType,
    ReportStatus,
    VerificationStatus,
    ChatMessageType,
)

__all__ = [
    "settings",
    "get_settings",
    "PasswordManager",
    "TokenManager",
    "SecurityUtils",
    "VeriLexException",
    "AuthenticationException",
    "AuthorizationException",
    "ValidationException",
    "ResourceNotFoundException",
    "DuplicateResourceException",
    "FileUploadException",
    "ProcessingException",
    "LLMException",
    "DatabaseException",
    "RateLimitException",
    "InvalidConfigurationException",
    "UserRole",
    "DocumentType",
    "RiskLevel",
    "AnalysisType",
    "ReportStatus",
    "VerificationStatus",
    "ChatMessageType",
]
