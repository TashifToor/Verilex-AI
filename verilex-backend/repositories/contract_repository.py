"""Contract repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import Optional
from uuid import UUID

from models.contract import Contract
from repositories.base import BaseRepository


class ContractRepository(BaseRepository[Contract]):
    """Contract repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(Contract, session)

    async def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[Contract]:
        """Get contracts by user ID."""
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
        """Count contracts by user ID."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_document_id(self, document_id: UUID) -> Optional[Contract]:
        """Get contract by document ID."""
        stmt = select(self.model).where(self.model.document_id == document_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_high_risk_contracts(self, user_id: UUID) -> list[Contract]:
        """Get high-risk contracts for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.risk_level.in_(["high", "critical"])
            )
        ).order_by(desc(self.model.risk_score))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_contract_type(self, user_id: UUID, contract_type: str) -> list[Contract]:
        """Get contracts by type for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.contract_type == contract_type
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_average_risk_score(self, user_id: UUID) -> float:
        """Get average risk score for a user."""
        from sqlalchemy import func
        stmt = select(func.avg(self.model.risk_score)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0.0
