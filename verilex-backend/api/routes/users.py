"""User API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_user_service, get_current_user, get_session
from core.exceptions import UserNotFoundException
from core.quota import get_quota_status
from core.constants import PlanType
from pydantic import BaseModel
from schemas.user import UserResponse, UserUpdate, UserDetailResponse
from schemas.responses import SuccessResponse, MessageResponse
from services.user_service import UserService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/profile", response_model=SuccessResponse[UserDetailResponse])
async def get_profile(
    current_user=Depends(get_current_user),
):
    """
    Get current user profile.

    Args:
        current_user: Current authenticated user

    Returns:
        Success response with user profile
    """
    return SuccessResponse(
        message="User profile retrieved",
        data=UserDetailResponse(**current_user.to_dict()),
    )


@router.put("/profile", response_model=SuccessResponse[UserDetailResponse])
async def update_profile(
    update_data: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user=Depends(get_current_user),
):
    """
    Update current user profile.

    Args:
        update_data: User update data
        user_service: User service
        current_user: Current authenticated user

    Returns:
        Success response with updated user profile
    """
    try:
        updated_user = await user_service.update_user(str(current_user.id), update_data)

        return SuccessResponse(
            message="User profile updated successfully",
            data=UserDetailResponse(**updated_user.to_dict()),
        )

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Profile update failed",
        )


class PlanUpdateRequest(BaseModel):
    plan: PlanType


@router.put("/plan", response_model=SuccessResponse[UserDetailResponse])
async def update_plan(
    payload: PlanUpdateRequest,
    user_service: UserService = Depends(get_user_service),
    current_user=Depends(get_current_user),
):
    """
    Change the current user's plan.

    NOTE: This is a mock upgrade endpoint for demo purposes — it does not
    process any real payment. Wire this up to a real payment provider
    (Stripe, etc.) before shipping this to real users.

    Args:
        payload: Requested plan
        user_service: User service
        current_user: Current authenticated user

    Returns:
        Success response with the updated user profile
    """
    try:
        updated_user = await user_service.update_user(
            str(current_user.id), UserUpdate(plan=payload.plan)
        )

        return SuccessResponse(
            message=f"Plan updated to {payload.plan.value}",
            data=UserDetailResponse(**updated_user.to_dict()),
        )

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Plan update error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Plan update failed",
        )


@router.get("/{user_id}", response_model=SuccessResponse[UserResponse])
async def get_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    current_user=Depends(get_current_user),
):
    """
    Get user by ID (admin only or self).

    Args:
        user_id: User ID
        user_service: User service
        current_user: Current authenticated user

    Returns:
        Success response with user data
    """
    # Only allow users to view their own profile or admin to view any
    if str(current_user.id) != user_id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user",
        )

    try:
        user = await user_service.get_user(user_id)

        return SuccessResponse(
            message="User retrieved",
            data=UserResponse(**user.to_dict()),
        )

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user",
        )


@router.delete("/profile", response_model=SuccessResponse[MessageResponse])
async def deactivate_account(
    user_service: UserService = Depends(get_user_service),
    current_user=Depends(get_current_user),
):
    """
    Deactivate current user account.

    Args:
        user_service: User service
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        await user_service.deactivate_user(str(current_user.id))

        return SuccessResponse(
            message="Account deactivated",
            data=MessageResponse(
                message="Your account has been deactivated",
                status="success",
            ),
        )

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Account deactivation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Account deactivation failed",
        )


@router.get("/stats/overview", response_model=SuccessResponse)
async def get_user_stats(
    user_service: UserService = Depends(get_user_service),
    current_user=Depends(get_current_user),
    session=Depends(get_session),
):
    """
    Get current user statistics.

    Args:
        user_service: User service
        current_user: Current authenticated user

    Returns:
        Success response with user statistics
    """
    try:
        stats = await user_service.get_user_stats(str(current_user.id))
        stats["quota"] = await get_quota_status(current_user, session)

        return SuccessResponse(
            message="User statistics retrieved",
            data=stats,
        )

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )
    except Exception as e:
        logger.error(f"Stats retrieval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics",
        )
