"""User repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from models.user import User
from repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """User repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await self.filter_by_one(email=email)

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return await self.filter_by_one(username=username)

    async def get_active_users(self) -> list[User]:
        """Get all active users."""
        stmt = select(self.model).where(self.model.is_active == True)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_verified_users(self) -> list[User]:
        """Get all verified users."""
        stmt = select(self.model).where(self.model.is_verified == True)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        return await self.exists(email=email)

    async def username_exists(self, username: str) -> bool:
        """Check if username already exists."""
        return await self.exists(username=username)
