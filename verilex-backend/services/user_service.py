"""User service for user profile management."""

import logging
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException
from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import UserUpdate, UserResponse

logger = logging.getLogger(__name__)


class UserService:
    """User service for profile and account management."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)

    async def get_user(self, user_id: str) -> User:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User object

        Raises:
            UserNotFoundException: If user not found
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(
                message="User not found",
                details={"user_id": user_id}
            )
        return user

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: User email

        Returns:
            User object or None
        """
        return await self.user_repo.get_by_email(email)

    async def update_user(self, user_id: str, update_data: UserUpdate) -> User:
        """
        Update user profile.

        Args:
            user_id: User ID
            update_data: Update data

        Returns:
            Updated user

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.get_user(user_id)

            # Update fields
            update_dict = update_data.model_dump(exclude_unset=True)
            updated_user = await self.user_repo.update(user_id, update_dict)

            if not updated_user:
                raise UserNotFoundException(
                    message="User not found"
                )

            await self.session.commit()

            logger.info(f"User profile updated: {user.email}")

            return updated_user

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"User update error: {str(e)}")
            await self.session.rollback()
            raise

    async def deactivate_user(self, user_id: str) -> User:
        """
        Deactivate user account.

        Args:
            user_id: User ID

        Returns:
            Deactivated user

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.get_user(user_id)
            user.is_active = False
            await self.session.commit()

            logger.info(f"User deactivated: {user.email}")

            return user

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"User deactivation error: {str(e)}")
            await self.session.rollback()
            raise

    async def activate_user(self, user_id: str) -> User:
        """
        Activate user account.

        Args:
            user_id: User ID

        Returns:
            Activated user

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.get_user(user_id)
            user.is_active = True
            await self.session.commit()

            logger.info(f"User activated: {user.email}")

            return user

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"User activation error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_active_users(self) -> List[User]:
        """Get all active users."""
        return await self.user_repo.get_active_users()

    async def get_verified_users(self) -> List[User]:
        """Get all verified users."""
        return await self.user_repo.get_verified_users()

    async def get_user_stats(self, user_id: str) -> dict:
        """
        Get user statistics.

        Args:
            user_id: User ID

        Returns:
            User statistics

        Raises:
            UserNotFoundException: If user not found
        """
        user = await self.get_user(user_id)

        # TODO: Add document, contract, report counts when services are created
        stats = {
            "user_id": str(user.id),
            "email": user.email,
            "username": user.username,
            "is_verified": user.is_verified,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "documents_count": 0,
            "contracts_count": 0,
            "reports_count": 0,
        }

        return stats
