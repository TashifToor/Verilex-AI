"""Chat repository for data access."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc, distinct
from typing import Optional
from uuid import UUID

from models.chat import Chat
from repositories.base import BaseRepository


class ChatRepository(BaseRepository[Chat]):
    """Chat repository with custom queries."""

    def __init__(self, session: AsyncSession):
        super().__init__(Chat, session)

    async def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[Chat]:
        """Get chats by user ID."""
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
        """Count chats by user ID."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_session_id(self, session_id: UUID) -> list[Chat]:
        """Get all messages in a session."""
        stmt = (
            select(self.model)
            .where(self.model.session_id == session_id)
            .order_by(self.model.created_at)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_sessions_by_user(self, user_id: UUID, skip: int = 0, limit: int = 20) -> list[UUID]:
        """Get unique session IDs for a user."""
        stmt = (
            select(distinct(self.model.session_id))
            .where(self.model.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(desc(self.model.created_at))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_document_id(self, user_id: UUID, document_id: UUID) -> list[Chat]:
        """Get chats related to a document."""
        stmt = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.document_id == document_id
            )
        ).order_by(self.model.created_at)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_recent_messages(self, user_id: UUID, limit: int = 50) -> list[Chat]:
        """Get recent messages for a user."""
        stmt = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(desc(self.model.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_messages_in_session(self, session_id: UUID) -> int:
        """Count messages in a session."""
        from sqlalchemy import func
        stmt = select(func.count(self.model.id)).where(self.model.session_id == session_id)
        result = await self.session.execute(stmt)
        return result.scalar() or 0
