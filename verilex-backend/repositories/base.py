"""Base repository class with common CRUD operations."""

from typing import TypeVar, Generic, List, Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, asc
from sqlalchemy.orm import DeclarativeBase
import logging

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=DeclarativeBase)


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations."""

    def __init__(self, model: type[T], session: AsyncSession):
        self.model = model
        self.session = session

    async def create(self, obj_in: dict) -> T:
        """Create a new record."""
        try:
            db_obj = self.model(**obj_in)
            self.session.add(db_obj)
            await self.session.flush()
            return db_obj
        except Exception as e:
            logger.error(f"Error creating {self.model.__name__}: {str(e)}")
            raise

    async def get_by_id(self, id: Any) -> Optional[T]:
        """Get a record by ID."""
        try:
            stmt = select(self.model).where(self.model.id == id)
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting {self.model.__name__} by ID: {str(e)}")
            raise

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 20,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
    ) -> List[T]:
        """Get all records with pagination."""
        try:
            stmt = select(self.model).offset(skip).limit(limit)

            if sort_by and hasattr(self.model, sort_by):
                sort_column = getattr(self.model, sort_by)
                if sort_order.lower() == "desc":
                    stmt = stmt.order_by(desc(sort_column))
                else:
                    stmt = stmt.order_by(asc(sort_column))

            result = await self.session.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Error getting all {self.model.__name__}: {str(e)}")
            raise

    async def count(self) -> int:
        """Count total records."""
        try:
            stmt = select(func.count(self.model.id))
            result = await self.session.execute(stmt)
            return result.scalar() or 0
        except Exception as e:
            logger.error(f"Error counting {self.model.__name__}: {str(e)}")
            raise

    async def update(self, id: Any, obj_in: dict) -> Optional[T]:
        """Update a record."""
        try:
            db_obj = await self.get_by_id(id)
            if not db_obj:
                return None

            for key, value in obj_in.items():
                if hasattr(db_obj, key):
                    setattr(db_obj, key, value)

            self.session.add(db_obj)
            await self.session.flush()
            return db_obj
        except Exception as e:
            logger.error(f"Error updating {self.model.__name__}: {str(e)}")
            raise

    async def delete(self, id: Any) -> bool:
        """Delete a record."""
        try:
            db_obj = await self.get_by_id(id)
            if not db_obj:
                return False

            await self.session.delete(db_obj)
            await self.session.flush()
            return True
        except Exception as e:
            logger.error(f"Error deleting {self.model.__name__}: {str(e)}")
            raise

    async def exists(self, **filters) -> bool:
        """Check if a record exists."""
        try:
            stmt = select(self.model).where(
                *[getattr(self.model, k) == v for k, v in filters.items()]
            )
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none() is not None
        except Exception as e:
            logger.error(f"Error checking existence of {self.model.__name__}: {str(e)}")
            raise

    async def filter_by(self, **filters) -> List[T]:
        """Filter records by criteria."""
        try:
            stmt = select(self.model).where(
                *[getattr(self.model, k) == v for k, v in filters.items()]
            )
            result = await self.session.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Error filtering {self.model.__name__}: {str(e)}")
            raise

    async def filter_by_one(self, **filters) -> Optional[T]:
        """Filter and return first record."""
        try:
            stmt = select(self.model).where(
                *[getattr(self.model, k) == v for k, v in filters.items()]
            )
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error filtering {self.model.__name__}: {str(e)}")
            raise
