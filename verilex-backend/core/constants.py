"""
Application constants and enumerations.
"""

from enum import Enum


class UserRole(str, Enum):
    """User roles in the system."""

    ADMIN = "admin"
    USER = "user"
    ANALYST = "analyst"


class PlanType(str, Enum):
    """Subscription plan tiers."""

    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class DocumentType(str, Enum):
    """Types of documents that can be uploaded."""

    CONTRACT = "contract"
    EMAIL = "email"
    INVOICE = "invoice"
    RECEIPT = "receipt"
    AGREEMENT = "agreement"
    NDA = "nda"
    EMPLOYMENT_CONTRACT = "employment_contract"
    RENTAL_AGREEMENT = "rental_agreement"
    PARTNERSHIP_AGREEMENT = "partnership_agreement"
    OTHER = "other"


class RiskLevel(str, Enum):
    """Risk levels for analysis results."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnalysisType(str, Enum):
    """Types of analysis that can be performed."""

    CONTRACT_ANALYSIS = "contract_analysis"
    SCAM_DETECTION = "scam_detection"
    BUSINESS_VERIFICATION = "business_verification"
    DOCUMENT_INTELLIGENCE = "document_intelligence"
    LEGAL_RESEARCH = "legal_research"


class ReportStatus(str, Enum):
    """Status of a report."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VerificationStatus(str, Enum):
    """Business verification status."""

    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    SUSPICIOUS = "suspicious"
    BLOCKED = "blocked"


class ChatMessageType(str, Enum):
    """Types of chat messages."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# Risk Score Thresholds
RISK_SCORE_THRESHOLDS = {
    "low": (0, 30),
    "medium": (30, 60),
    "high": (60, 85),
    "critical": (85, 100),
}

# Default values
DEFAULT_RISK_SCORE = 50.0
DEFAULT_CONFIDENCE_SCORE = 0.7
DEFAULT_TRUST_SCORE = 50.0

# File size limits (in bytes)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
MIN_FILE_SIZE = 1024  # 1KB

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "txt": "text/plain",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
}

# LLM Configuration
LLM_TIMEOUT = 30  # seconds
LLM_MAX_RETRIES = 3
LLM_RETRY_DELAY = 2  # seconds

# Cache TTL (in seconds)
CACHE_TTL_SHORT = 300  # 5 minutes
CACHE_TTL_MEDIUM = 3600  # 1 hour
CACHE_TTL_LONG = 86400  # 24 hours

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Rate limiting
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_PERIOD = 60  # seconds

# Email templates
EMAIL_TEMPLATES = {
    "verification": "email_verification.html",
    "password_reset": "password_reset.html",
    "report_ready": "report_ready.html",
}

# Common messages
MESSAGES = {
    "success": "Operation completed successfully",
    "error": "An error occurred",
    "not_found": "Resource not found",
    "unauthorized": "Unauthorized access",
    "forbidden": "Access forbidden",
    "invalid_input": "Invalid input provided",
    "processing": "Processing your request",
    "completed": "Processing completed",
}
