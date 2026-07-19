"""Authentication API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime

from api.dependencies import get_auth_service, get_user_service, get_current_user
from core.exceptions import (
    InvalidCredentialsException,
    UserAlreadyExistsException,
    UserNotFoundException,
    InvalidTokenException,
)
from schemas.auth import (
    LoginRequest,
    SignupRequest,
    LoginResponse,
    RefreshTokenRequest,
    ChangePasswordRequest,
    VerifyEmailRequest,
    EmailVerificationResponse,
)
from schemas.responses import SuccessResponse, MessageResponse
from schemas.user import UserResponse
from services.auth_service import AuthService
from services.user_service import UserService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/signup", response_model=SuccessResponse[LoginResponse])
async def signup(
    signup_data: SignupRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Register a new user.

    Args:
        signup_data: User signup information

    Returns:
        Success response with tokens and user info
    """
    try:
        user, tokens = await auth_service.signup(signup_data)

        return SuccessResponse(
            message="User registered successfully",
            data=LoginResponse(
                access_token=tokens.access_token,
                refresh_token=tokens.refresh_token,
                token_type=tokens.token_type,
                user=user.to_dict(),
            ),
        )

    except UserAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Signup failed",
        )


@router.post("/login", response_model=SuccessResponse[LoginResponse])
async def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Authenticate user and generate tokens.

    Args:
        login_data: User login credentials

    Returns:
        Success response with tokens and user info
    """
    try:
        user, tokens = await auth_service.login(login_data)

        return SuccessResponse(
            message="Login successful",
            data=LoginResponse(
                access_token=tokens.access_token,
                refresh_token=tokens.refresh_token,
                token_type=tokens.token_type,
                user=user.to_dict(),
            ),
        )

    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed",
        )


@router.post("/refresh", response_model=SuccessResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Refresh access token using refresh token.

    Args:
        request: Refresh token request

    Returns:
        Success response with new tokens
    """
    try:
        tokens = await auth_service.refresh_token(request.refresh_token)

        return SuccessResponse(
            message="Token refreshed successfully",
            data={
                "access_token": tokens.access_token,
                "refresh_token": tokens.refresh_token,
                "token_type": tokens.token_type,
                "expires_in": tokens.expires_in,
            },
        )

    except InvalidTokenException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed",
        )


@router.post("/verify-email", response_model=SuccessResponse[EmailVerificationResponse])
async def verify_email(
    request: VerifyEmailRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Verify user email address.

    Args:
        request: Email verification request with token

    Returns:
        Success response with verification status
    """
    try:
        user = await auth_service.verify_email(request.token)

        return SuccessResponse(
            message="Email verified successfully",
            data=EmailVerificationResponse(
                message="Your email has been verified",
                verified=True,
            ),
        )

    except InvalidTokenException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
        )
    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Email verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email verification failed",
        )


@router.post("/change-password", response_model=SuccessResponse[MessageResponse])
async def change_password(
    request: ChangePasswordRequest,
    auth_service: AuthService = Depends(get_auth_service),
    current_user=Depends(get_current_user),
):
    """
    Change user password.

    Args:
        request: Password change request
        auth_service: Authentication service
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        await auth_service.change_password(
            str(current_user.id),
            request.current_password,
            request.new_password,
        )

        return SuccessResponse(
            message="Password changed successfully",
            data=MessageResponse(
                message="Your password has been changed",
                status="success",
            ),
        )

    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Password change error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password change failed",
        )


@router.post("/logout", response_model=SuccessResponse[MessageResponse])
async def logout(current_user=Depends(get_current_user)):
    """
    Logout user (invalidate tokens on client side).

    Args:
        current_user: Current authenticated user

    Returns:
        Success response
    """
    logger.info(f"User logged out: {current_user.email}")

    return SuccessResponse(
        message="Logout successful",
        data=MessageResponse(
            message="You have been logged out",
            status="success",
        ),
    )


@router.get("/me", response_model=SuccessResponse[UserResponse])
async def get_current_user_info(current_user=Depends(get_current_user)):
    """
    Get current user information.

    Args:
        current_user: Current authenticated user

    Returns:
        Success response with user data
    """
    return SuccessResponse(
        message="User information retrieved",
        data=UserResponse(**current_user.to_dict()),
    )
