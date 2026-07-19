"""Dependency injection for FastAPI routes."""

import logging
from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from core.security import TokenManager
from core.exceptions import InvalidTokenException
from db import get_db
from models.user import User
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from services.user_service import UserService

logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()


from db import db_manager

async def get_session() -> AsyncGenerator:
    """Get database session."""
    async with db_manager.get_session() as session:
        yield session


async def get_auth_service(session=Depends(get_session)) -> AuthService:
    """Get authentication service."""
    return AuthService(session)


async def get_user_service(session=Depends(get_session)) -> UserService:
    """Get user service."""
    return UserService(session)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session=Depends(get_session),
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP bearer credentials
        session: Database session

    Returns:
        Current user

    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        token = credentials.credentials

        # Decode token
        payload = TokenManager.decode_token(token)
        user_id = payload.get("sub")

        if not user_id:
            raise InvalidTokenException(
                message="Invalid token"
            )

        # Get user from database
        user_repo = UserRepository(session)
        user = await user_repo.get_by_id(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return user

    except InvalidTokenException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
        )


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials = Depends(security) if False else None,
    session=Depends(get_session),
) -> User | None:
    """
    Get current user if authenticated, otherwise None.

    Args:
        credentials: HTTP bearer credentials (optional)
        session: Database session

    Returns:
        Current user or None
    """
    if not credentials:
        return None

    try:
        return await get_current_user(credentials, session)
    except HTTPException:
        return None
