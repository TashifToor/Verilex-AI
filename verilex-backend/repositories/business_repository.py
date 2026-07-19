"""Business repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import Optional
from uuid import UUID

from models.business import Business
from repositories.base import BaseRepository


class BusinessRepository(BaseRepository[Business]):
    """Business repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(Business, session)

    async def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[Business]:
        """Get businesses by user ID."""
        stmt = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(desc(self.model.created_at))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_by_user_id(self, user_id: UUID) -> int:
        """Count businesses by user ID."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_website_url(self, user_id: UUID, website_url: str) -> Optional[Business]:
        """Get business by website URL for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.website_url == website_url
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_business_name(self, user_id: UUID, business_name: str) -> list[Business]:
        """Get businesses by name for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.business_name.ilike(f"%{business_name}%")
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_suspicious_businesses(self, user_id: UUID) -> list[Business]:
        """Get suspicious businesses for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.verification_status.in_(["suspicious", "blocked"])
            )
        ).order_by(self.model.trust_score)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_verified_businesses(self, user_id: UUID) -> list[Business]:
        """Get verified businesses for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.verification_status == "verified"
            )
        ).order_by(desc(self.model.trust_score))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_average_trust_score(self, user_id: UUID) -> float:
        """Get average trust score for a user."""
        from sqlalchemy import func
        stmt = select(func.avg(self.model.trust_score)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0.0
