"""User settings service."""

import logging
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException
from repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class SettingsService:
    """User settings service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)

    async def get_settings(self, user_id: str) -> dict:
        """
        Get user settings.

        Args:
            user_id: User ID

        Returns:
            Settings dictionary

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            settings = {
                "user_id": str(user.id),
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "company": user.company,
                "role": user.role.value if user.role else "user",
                "is_verified": user.is_verified,
                "is_active": user.is_active,
                "preferences": {
                    "notifications_enabled": True,
                    "email_alerts": True,
                    "high_risk_alerts": True,
                    "weekly_summary": True,
                    "theme": "light",
                    "language": "en",
                },
                "privacy": {
                    "profile_public": False,
                    "share_analytics": True,
                    "data_retention_days": 90,
                },
                "security": {
                    "two_factor_enabled": False,
                    "login_notifications": True,
                    "ip_whitelist_enabled": False,
                },
            }

            return settings

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Get settings error: {str(e)}")
            raise

    async def update_settings(
        self,
        user_id: str,
        preferences: dict = None,
        privacy: dict = None,
        security: dict = None,
    ) -> dict:
        """
        Update user settings.

        Args:
            user_id: User ID
            preferences: Preferences to update
            privacy: Privacy settings to update
            security: Security settings to update

        Returns:
            Updated settings

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            # TODO: Store settings in database (add settings column to User model)
            # For now, return updated settings

            settings = await self.get_settings(user_id)

            if preferences:
                settings["preferences"].update(preferences)
            if privacy:
                settings["privacy"].update(privacy)
            if security:
                settings["security"].update(security)

            logger.info(f"Settings updated for user: {user_id}")

            return settings

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Update settings error: {str(e)}")
            raise

    async def get_notification_settings(self, user_id: str) -> dict:
        """Get notification settings for user."""
        settings = await self.get_settings(user_id)
        return settings.get("preferences", {})

    async def get_privacy_settings(self, user_id: str) -> dict:
        """Get privacy settings for user."""
        settings = await self.get_settings(user_id)
        return settings.get("privacy", {})

    async def get_security_settings(self, user_id: str) -> dict:
        """Get security settings for user."""
        settings = await self.get_settings(user_id)
        return settings.get("security", {})
