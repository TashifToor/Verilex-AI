"""Authentication service for user login, signup, and token management."""

import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from core.exceptions import (
    InvalidCredentialsException,
    UserAlreadyExistsException,
    UserNotFoundException,
    InvalidTokenException,
)
from models.user import User
from repositories.user_repository import UserRepository
from schemas.auth import LoginRequest, SignupRequest, TokenResponse

logger = logging.getLogger(__name__)


class AuthService:
    """Authentication service for user management."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)

    async def signup(self, signup_data: SignupRequest) -> Tuple[User, TokenResponse]:
        """
        Register a new user.

        Args:
            signup_data: User signup information

        Returns:
            Tuple of (User, TokenResponse)

        Raises:
            UserAlreadyExistsException: If email or username already exists
        """
        try:
            # Check if email already exists
            if await self.user_repo.email_exists(signup_data.email):
                raise UserAlreadyExistsException(
                    message="Email already registered",
                    details={"email": signup_data.email}
                )

            # Check if username already exists
            if await self.user_repo.username_exists(signup_data.username):
                raise UserAlreadyExistsException(
                    message="Username already taken",
                    details={"username": signup_data.username}
                )

            # Create new user
            password_hash = hash_password(signup_data.password)
            user_data = {
                "email": signup_data.email,
                "username": signup_data.username,
                "password_hash": password_hash,
                "full_name": signup_data.full_name,
                "company": signup_data.company,
                "is_verified": False,  # Email verification required
                "is_active": True,
            }

            user = await self.user_repo.create(user_data)
            await self.session.commit()

            logger.info(f"New user registered: {user.email}")

            # Generate tokens
            tokens = self._generate_tokens(user)

            return user, tokens

        except UserAlreadyExistsException:
            raise
        except Exception as e:
            logger.error(f"Signup error: {str(e)}")
            await self.session.rollback()
            raise

    async def login(self, login_data: LoginRequest) -> Tuple[User, TokenResponse]:
        """
        Authenticate user and generate tokens.

        Args:
            login_data: User login credentials

        Returns:
            Tuple of (User, TokenResponse)

        Raises:
            InvalidCredentialsException: If credentials are invalid
        """
        try:
            # Find user by email
            user = await self.user_repo.get_by_email(login_data.email)
            if not user:
                raise InvalidCredentialsException(
                    message="Invalid email or password"
                )

            # Verify password
            if not verify_password(login_data.password, user.password_hash):
                raise InvalidCredentialsException(
                    message="Invalid email or password"
                )

            # Check if user is active
            if not user.is_active:
                raise InvalidCredentialsException(
                    message="User account is inactive"
                )

            # Update last login
            user.last_login = datetime.utcnow()
            await self.session.commit()

            logger.info(f"User logged in: {user.email}")

            # Generate tokens
            tokens = self._generate_tokens(user)

            return user, tokens

        except InvalidCredentialsException:
            raise
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            raise

    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """
        Refresh access token using refresh token.

        Args:
            refresh_token: Refresh token

        Returns:
            New TokenResponse

        Raises:
            InvalidTokenException: If token is invalid or expired
        """
        try:
            # Decode refresh token
            payload = decode_token(refresh_token)
            user_id = payload.get("sub")

            if not user_id:
                raise InvalidTokenException(
                    message="Invalid refresh token"
                )

            # Get user
            user = await self.user_repo.get_by_id(user_id)
            if not user or not user.is_active:
                raise InvalidTokenException(
                    message="User not found or inactive"
                )

            logger.info(f"Token refreshed for user: {user.email}")

            # Generate new tokens
            return self._generate_tokens(user)

        except InvalidTokenException:
            raise
        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}")
            raise InvalidTokenException(
                message="Failed to refresh token"
            )

    async def verify_email(self, token: str) -> User:
        """
        Verify user email address.

        Args:
            token: Email verification token

        Returns:
            Verified user

        Raises:
            InvalidTokenException: If token is invalid
        """
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")

            if not user_id:
                raise InvalidTokenException(
                    message="Invalid verification token"
                )

            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found"
                )

            user.is_verified = True
            await self.session.commit()

            logger.info(f"Email verified for user: {user.email}")

            return user

        except (InvalidTokenException, UserNotFoundException):
            raise
        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            raise InvalidTokenException(
                message="Failed to verify email"
            )

    async def change_password(self, user_id: str, current_password: str, new_password: str) -> User:
        """
        Change user password.

        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password

        Returns:
            Updated user

        Raises:
            InvalidCredentialsException: If current password is incorrect
        """
        try:
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found"
                )

            # Verify current password
            if not verify_password(current_password, user.password_hash):
                raise InvalidCredentialsException(
                    message="Current password is incorrect"
                )

            # Update password
            user.password_hash = hash_password(new_password)
            await self.session.commit()

            logger.info(f"Password changed for user: {user.email}")

            return user

        except (InvalidCredentialsException, UserNotFoundException):
            raise
        except Exception as e:
            logger.error(f"Password change error: {str(e)}")
            await self.session.rollback()
            raise

    @staticmethod
    def _generate_tokens(user: User) -> TokenResponse:
        """
        Generate access and refresh tokens for user.

        Args:
            user: User object

        Returns:
            TokenResponse with tokens
        """
        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=1800,  # 30 minutes
        )
