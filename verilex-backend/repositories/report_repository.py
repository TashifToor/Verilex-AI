"""Report repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import Optional
from uuid import UUID

from models.report import Report
from repositories.base import BaseRepository


class ReportRepository(BaseRepository[Report]):
    """Report repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(Report, session)

    async def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[Report]:
        """Get reports by user ID."""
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
        """Count reports by user ID."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def count_by_user_id_since(self, user_id: UUID, since) -> int:
        """Count reports created by a user since a given datetime (used for plan quotas)."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(
            and_(
                self.model.user_id == user_id,
                self.model.created_at >= since,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_document_id(self, document_id: UUID) -> Optional[Report]:
        """Get report by document ID."""
        stmt = select(self.model).where(self.model.document_id == document_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_status(self, user_id: UUID, status: str) -> list[Report]:
        """Get reports by status for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.status == status
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_report_type(self, user_id: UUID, report_type: str) -> list[Report]:
        """Get reports by type for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.report_type == report_type
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_high_priority_reports(self, user_id: UUID) -> list[Report]:
        """Get high priority reports for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.priority.in_(["high", "critical"])
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_completed_reports(self, user_id: UUID) -> list[Report]:
        """Get completed reports for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.status == "completed"
            )
        ).order_by(desc(self.model.created_at))
        result = await self.session.execute(stmt)
        return result.scalars().all()
