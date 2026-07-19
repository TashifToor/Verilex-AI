"""
Custom exception classes for the application.
"""

from typing import Optional, Any
from fastapi import status


class VeriLexException(Exception):
    """Base exception for the application."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code: Optional[str] = None,
        details: Optional[dict] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or "INTERNAL_ERROR"
        self.details = details or {}
        super().__init__(message)


# ==========================================================
# Authentication Exceptions
# ==========================================================

class AuthenticationException(VeriLexException):
    def __init__(self, message="Authentication failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTH_ERROR",
            **kwargs,
        )


class AuthorizationException(VeriLexException):
    def __init__(self, message="Insufficient permissions", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
            **kwargs,
        )


class InvalidCredentialsException(AuthenticationException):
    def __init__(self, message="Invalid email or password", **kwargs):
        super().__init__(message=message, **kwargs)


class InvalidTokenException(AuthenticationException):
    def __init__(self, message="Invalid or expired token", **kwargs):
        super().__init__(message=message, **kwargs)


class TokenExpiredException(AuthenticationException):
    def __init__(self, message="Token expired", **kwargs):
        super().__init__(message=message, **kwargs)


# ==========================================================
# Validation
# ==========================================================

class ValidationException(VeriLexException):
    def __init__(self, message="Validation failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            **kwargs,
        )


# ==========================================================
# Resource Exceptions
# ==========================================================

class ResourceNotFoundException(VeriLexException):
    def __init__(self, resource: str = "Resource", identifier: Any = None, **kwargs):
        if identifier is None:
            message = f"{resource} not found"
        else:
            message = f"{resource} with identifier '{identifier}' not found"

        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
            **kwargs,
        )


class DuplicateResourceException(VeriLexException):
    def __init__(self, resource: str, field: str, value: Any, **kwargs):
        super().__init__(
            message=f"{resource} with {field} '{value}' already exists",
            status_code=status.HTTP_409_CONFLICT,
            error_code="DUPLICATE_RESOURCE",
            **kwargs,
        )


# ==========================================================
# User Exceptions
# ==========================================================

class UserNotFoundException(ResourceNotFoundException):
    def __init__(self, identifier=None, message=None, **kwargs):
        if message:
            VeriLexException.__init__(
                self,
                message=message,
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="USER_NOT_FOUND",
                **kwargs,
            )
        else:
            super().__init__("User", identifier, **kwargs)


class UserAlreadyExistsException(VeriLexException):
    def __init__(self, message="User already exists", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            error_code="USER_ALREADY_EXISTS",
            **kwargs,
        )


# ==========================================================
# File / Processing
# ==========================================================

class FileUploadException(VeriLexException):
    def __init__(self, message="File upload failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="FILE_UPLOAD_ERROR",
            **kwargs,
        )


class ProcessingException(VeriLexException):
    def __init__(self, message="Document processing failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="PROCESSING_ERROR",
            **kwargs,
        )


class LLMException(VeriLexException):
    def __init__(self, message="LLM processing failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="LLM_ERROR",
            **kwargs,
        )


class DatabaseException(VeriLexException):
    def __init__(self, message="Database operation failed", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="DATABASE_ERROR",
            **kwargs,
        )


class RateLimitException(VeriLexException):
    def __init__(self, message="Rate limit exceeded", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="RATE_LIMIT_EXCEEDED",
            **kwargs,
        )


class QuotaExceededException(VeriLexException):
    def __init__(self, message="Monthly analysis quota exceeded", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="QUOTA_EXCEEDED",
            **kwargs,
        )


class InvalidConfigurationException(VeriLexException):
    def __init__(self, message="Invalid configuration", **kwargs):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INVALID_CONFIG",
            **kwargs,
        )
    
# ==========================================================
# Document Exceptions
# ==========================================================

class DocumentNotFoundException(ResourceNotFoundException):
    """Raised when a document is not found."""

    def __init__(self, identifier=None, message=None, **kwargs):
        if message:
            VeriLexException.__init__(
                self,
                message=message,
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="DOCUMENT_NOT_FOUND",
                **kwargs,
            )
        else:
            super().__init__("Document", identifier, **kwargs)


class DocumentAlreadyExistsException(DuplicateResourceException):
    """Raised when a document already exists."""

    def __init__(self, identifier="Unknown", **kwargs):
        super().__init__(
            resource="Document",
            field="id",
            value=identifier,
            **kwargs,
        )