"""
Database connection and session management.
"""

from sqlalchemy import create_engine, event, Engine
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.pool import NullPool, QueuePool
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Generator
import logging

from core.config import settings
from core.exceptions import DatabaseException

logger = logging.getLogger(__name__)

# Base class for all models
Base = declarative_base()


class DatabaseManager:
    """Manages database connections and sessions."""

    def __init__(self):
        self.engine = None
        self.async_engine = None
        self.SessionLocal = None
        self.AsyncSessionLocal = None

    async def initialize(self):
        """Initialize async database engine and session factory."""
        try:
            # Convert postgresql:// to postgresql+asyncpg://
            db_url = settings.DATABASE_URL.replace(
                "postgresql://", "postgresql+asyncpg://"
            )

            self.async_engine = create_async_engine(
                db_url,
                echo=settings.DATABASE_ECHO,
                pool_size=settings.DATABASE_POOL_SIZE,
                max_overflow=settings.DATABASE_MAX_OVERFLOW,
                pool_pre_ping=True,
                pool_recycle=3600,
            )

            self.AsyncSessionLocal = async_sessionmaker(
                self.async_engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
            )

            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise DatabaseException(f"Database initialization failed: {str(e)}")

    async def close(self):
        """Close database connections."""
        if self.async_engine:
            await self.async_engine.dispose()
            logger.info("Database connections closed")

    async def create_tables(self):
        """Create all database tables."""
        try:
            async with self.async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {str(e)}")
            raise DatabaseException(f"Failed to create tables: {str(e)}")

    async def drop_tables(self):
        """Drop all database tables (use with caution)."""
        try:
            async with self.async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)
            logger.info("Database tables dropped")
        except Exception as e:
            logger.error(f"Failed to drop tables: {str(e)}")
            raise DatabaseException(f"Failed to drop tables: {str(e)}")

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an async database session."""
        if not self.AsyncSessionLocal:
            raise DatabaseException("Database not initialized")

        session = self.AsyncSessionLocal()
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {str(e)}")
            raise
        finally:
            await session.close()


# Global database manager instance
db_manager = DatabaseManager()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database session in routes."""
    async with db_manager.get_session() as session:
        yield session


# Synchronous database setup for migrations
def get_sync_engine():
    """Get synchronous engine for Alembic migrations."""
    return create_engine(
        settings.DATABASE_URL,
        echo=settings.DATABASE_ECHO,
        poolclass=NullPool,
    )


def get_sync_session() -> Generator[Session, None, None]:
    """Get synchronous session for Alembic."""
    engine = get_sync_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
