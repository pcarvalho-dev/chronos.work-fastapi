"""
Pytest configuration and fixtures for testing.
"""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import event, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import Company, User
from app.core.security import hash_password


# Test database URL (use in-memory SQLite for speed)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_db(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def test_company(test_db: AsyncSession) -> Company:
    """Create a test company."""
    company = Company(
        name="Test Company",
        cnpj="12345678901234",
        email="test@company.com",
        phone="11999999999",
    )
    test_db.add(company)
    await test_db.commit()
    await test_db.refresh(company)
    return company


@pytest_asyncio.fixture(scope="function")
async def test_manager(test_db: AsyncSession, test_company: Company) -> User:
    """Create a test manager user."""
    manager = User(
        name="Test Manager",
        email="manager@test.com",
        password=hash_password("TestPassword123!"),
        role="manager",
        company_id=test_company.id,
        is_active=True,
        is_approved=True,
    )
    test_db.add(manager)
    await test_db.commit()
    await test_db.refresh(manager)
    return manager


@pytest_asyncio.fixture(scope="function")
async def test_employee(test_db: AsyncSession, test_company: Company) -> User:
    """Create a test employee user."""
    employee = User(
        name="Test Employee",
        email="employee@test.com",
        password=hash_password("TestPassword123!"),
        role="employee",
        company_id=test_company.id,
        is_active=True,
        is_approved=True,
    )
    test_db.add(employee)
    await test_db.commit()
    await test_db.refresh(employee)
    return employee


@pytest.fixture(scope="function")
def client(test_db: AsyncSession) -> TestClient:
    """Create test client with dependency override."""

    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
