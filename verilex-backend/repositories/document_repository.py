"""Document repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import Optional
from uuid import UUID

from models.document import Document
from repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    """Document repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(Document, session)

    async def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[Document]:
        """Get documents by user ID."""
        stmt = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_by_user_id(self, user_id: UUID) -> int:
        """Count documents by user ID."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_filename(self, user_id: UUID, filename: str) -> Optional[Document]:
        """Get document by filename for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.filename == filename
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_document_type(self, user_id: UUID, document_type: str) -> list[Document]:
        """Get documents by type for a user."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.document_type == document_type
            )
        ).order_by(self.model.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_recent_documents(self, user_id: UUID, limit: int = 10) -> list[Document]:
        """Get recent documents for a user."""
        stmt = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(self.model.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
