"""Pytest configuration and fixtures."""

import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from main import app
from core.security import create_access_token, hash_password
from db import get_db
from models.user import User
from models.document import Document


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_db_session():
    """Create test database session."""
    # Use in-memory SQLite for testing
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )

    async with engine.begin() as conn:
        # Create tables
        from models.user import Base
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session

    await engine.dispose()


@pytest.fixture
async def client(test_db_session):
    """Create test client."""
    async def override_get_db():
        yield test_db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(test_db_session):
    """Create test user."""
    user = User(
        email="testuser@example.com",
        username="testuser",
        password_hash=hash_password("testpassword"),
        full_name="Test User",
        company="Test Company",
        is_verified=True,
        is_active=True,
    )
    test_db_session.add(user)
    await test_db_session.commit()
    await test_db_session.refresh(user)
    return user


@pytest.fixture
async def access_token(test_user):
    """Create access token for test user."""
    return create_access_token(str(test_user.id))


@pytest.fixture
async def test_document(test_db_session, test_user):
    """Create test document."""
    document = Document(
        user_id=test_user.id,
        filename="test_contract.pdf",
        file_path="/uploads/test_contract.pdf",
        file_type="pdf",
        file_size=102400,
        document_type="contract",
        content="This is a test contract content...",
    )
    test_db_session.add(document)
    await test_db_session.commit()
    await test_db_session.refresh(document)
    return document
