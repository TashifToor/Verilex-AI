"""
Security utilities for JWT, password hashing, and authentication.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from core.config import settings
from core.exceptions import AuthenticationException


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class PasswordManager:
    """Manages password hashing and verification."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)


class TokenManager:
    """Manages JWT token creation and validation."""
    
   

    @staticmethod
    def create_access_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM,
        )
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM,
        )
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Dict[str, Any]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
            )
            return payload
        except JWTError as e:
            raise AuthenticationException(f"Invalid token: {str(e)}")
        
    @staticmethod
    def decode_token(token: str) -> Dict[str, Any]:
        """Decode JWT token."""
        return TokenManager.verify_token(token)

    @staticmethod
    def get_user_id_from_token(token: str) -> str:
        """Extract user ID from token."""
        payload = TokenManager.verify_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationException("Invalid token: missing user ID")
        return user_id


class SecurityUtils:
    """General security utilities."""

    @staticmethod
    def is_token_expired(token: str) -> bool:
        """Check if a token is expired."""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
            )
            exp = payload.get("exp")
            if exp:
                return datetime.fromtimestamp(exp) < datetime.utcnow()
            return False
        except JWTError:
            return True

    @staticmethod
    def create_token_pair(user_id: str) -> Dict[str, str]:
        """Create both access and refresh tokens."""
        access_token = TokenManager.create_access_token({"sub": user_id})
        refresh_token = TokenManager.create_refresh_token({"sub": user_id})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

def hash_password(password: str) -> str:
    return PasswordManager.hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return PasswordManager.verify_password(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta=None) -> str:
    return TokenManager.create_access_token(data, expires_delta)


def create_refresh_token(data: dict) -> str:
    return TokenManager.create_refresh_token(data)


def decode_token(token: str) -> dict:
    return TokenManager.verify_token(token)