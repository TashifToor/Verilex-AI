"""Settings API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from db import get_db
from schemas.responses import SuccessResponse, MessageResponse
from services.settings_service import SettingsService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=SuccessResponse)
async def get_settings(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get user settings.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with user settings
    """
    try:
        settings_service = SettingsService(session)
        settings = await settings_service.get_settings(str(current_user.id))

        return SuccessResponse(
            message="Settings retrieved",
            data=settings,
        )

    except Exception as e:
        logger.error(f"Get settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve settings",
        )


@router.put("", response_model=SuccessResponse)
async def update_settings(
    preferences: dict = None,
    privacy: dict = None,
    security: dict = None,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Update user settings.

    Args:
        preferences: Preferences to update
        privacy: Privacy settings to update
        security: Security settings to update
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with updated settings
    """
    try:
        settings_service = SettingsService(session)
        updated_settings = await settings_service.update_settings(
            str(current_user.id),
            preferences,
            privacy,
            security,
        )

        return SuccessResponse(
            message="Settings updated successfully",
            data=updated_settings,
        )

    except Exception as e:
        logger.error(f"Update settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update settings",
        )


@router.get("/notifications", response_model=SuccessResponse)
async def get_notification_settings(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get notification settings.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with notification settings
    """
    try:
        settings_service = SettingsService(session)
        notifications = await settings_service.get_notification_settings(str(current_user.id))

        return SuccessResponse(
            message="Notification settings retrieved",
            data=notifications,
        )

    except Exception as e:
        logger.error(f"Get notification settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notification settings",
        )


@router.put("/notifications", response_model=SuccessResponse[MessageResponse])
async def update_notification_settings(
    settings: dict,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Update notification settings.

    Args:
        settings: Notification settings to update
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        settings_service = SettingsService(session)
        await settings_service.update_settings(str(current_user.id), preferences=settings)

        return SuccessResponse(
            message="Notification settings updated",
            data=MessageResponse(
                message="Your notification settings have been updated",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Update notification settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update notification settings",
        )


@router.get("/privacy", response_model=SuccessResponse)
async def get_privacy_settings(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get privacy settings.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with privacy settings
    """
    try:
        settings_service = SettingsService(session)
        privacy = await settings_service.get_privacy_settings(str(current_user.id))

        return SuccessResponse(
            message="Privacy settings retrieved",
            data=privacy,
        )

    except Exception as e:
        logger.error(f"Get privacy settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve privacy settings",
        )


@router.put("/privacy", response_model=SuccessResponse[MessageResponse])
async def update_privacy_settings(
    settings: dict,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Update privacy settings.

    Args:
        settings: Privacy settings to update
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        settings_service = SettingsService(session)
        await settings_service.update_settings(str(current_user.id), privacy=settings)

        return SuccessResponse(
            message="Privacy settings updated",
            data=MessageResponse(
                message="Your privacy settings have been updated",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Update privacy settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update privacy settings",
        )


@router.get("/security", response_model=SuccessResponse)
async def get_security_settings(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get security settings.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with security settings
    """
    try:
        settings_service = SettingsService(session)
        security = await settings_service.get_security_settings(str(current_user.id))

        return SuccessResponse(
            message="Security settings retrieved",
            data=security,
        )

    except Exception as e:
        logger.error(f"Get security settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve security settings",
        )


@router.put("/security", response_model=SuccessResponse[MessageResponse])
async def update_security_settings(
    settings: dict,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Update security settings.

    Args:
        settings: Security settings to update
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        settings_service = SettingsService(session)
        await settings_service.update_settings(str(current_user.id), security=settings)

        return SuccessResponse(
            message="Security settings updated",
            data=MessageResponse(
                message="Your security settings have been updated",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Update security settings error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update security settings",
        )
