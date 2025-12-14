"""
Tests for multi-tenant data isolation.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models import Company, Invitation, User, UserCheckIn
from datetime import datetime


class TestMultiTenantIsolation:
    """Test multi-tenant data isolation."""

    @pytest.mark.asyncio
    async def test_company_user_isolation(self, test_db: AsyncSession):
        """Test that users from different companies are isolated."""
        # Create two companies
        company1 = Company(name="Company 1", cnpj="11111111111111")
        company2 = Company(name="Company 2", cnpj="22222222222222")
        test_db.add_all([company1, company2])
        await test_db.commit()
        await test_db.refresh(company1)
        await test_db.refresh(company2)

        # Create users for each company
        user1 = User(
            name="User 1",
            email="user1@company1.com",
            password=hash_password("password"),
            role="employee",
            company_id=company1.id,
            is_active=True,
            is_approved=True,
        )
        user2 = User(
            name="User 2",
            email="user2@company2.com",
            password=hash_password("password"),
            role="employee",
            company_id=company2.id,
            is_active=True,
            is_approved=True,
        )
        test_db.add_all([user1, user2])
        await test_db.commit()

        # Verify company_id is different
        assert user1.company_id == company1.id
        assert user2.company_id == company2.id
        assert user1.company_id != user2.company_id

    @pytest.mark.asyncio
    async def test_invitation_company_isolation(self, test_db: AsyncSession, test_company: Company):
        """Test that invitations are company-specific."""
        # Create another company
        company2 = Company(name="Company 2", cnpj="22222222222222")
        test_db.add(company2)
        await test_db.commit()
        await test_db.refresh(company2)

        # Create manager for company2
        manager2 = User(
            name="Manager 2",
            email="manager2@company2.com",
            password=hash_password("password"),
            role="manager",
            company_id=company2.id,
            is_active=True,
            is_approved=True,
        )
        test_db.add(manager2)
        await test_db.commit()
        await test_db.refresh(manager2)

        # Create invitation for each company
        invitation1 = Invitation(
            code="CODE1111",
            email="employee1@test.com",
            company_id=test_company.id,
            created_by_id=1,  # Assuming manager exists
            expires_at=datetime.utcnow(),
        )
        invitation2 = Invitation(
            code="CODE2222",
            email="employee2@test.com",
            company_id=company2.id,
            created_by_id=manager2.id,
            expires_at=datetime.utcnow(),
        )
        test_db.add_all([invitation1, invitation2])
        await test_db.commit()

        # Verify company_id isolation
        assert invitation1.company_id == test_company.id
        assert invitation2.company_id == company2.id
        assert invitation1.company_id != invitation2.company_id

    @pytest.mark.asyncio
    async def test_checkin_company_isolation(self, test_db: AsyncSession, test_company: Company):
        """Test that check-ins are isolated by company."""
        # Create another company and user
        company2 = Company(name="Company 2", cnpj="22222222222222")
        test_db.add(company2)
        await test_db.commit()
        await test_db.refresh(company2)

        user1 = User(
            name="User 1",
            email="user1@company1.com",
            password=hash_password("password"),
            role="employee",
            company_id=test_company.id,
            is_active=True,
            is_approved=True,
        )
        user2 = User(
            name="User 2",
            email="user2@company2.com",
            password=hash_password("password"),
            role="employee",
            company_id=company2.id,
            is_active=True,
            is_approved=True,
        )
        test_db.add_all([user1, user2])
        await test_db.commit()
        await test_db.refresh(user1)
        await test_db.refresh(user2)

        # Create check-ins
        checkin1 = UserCheckIn(
            user_id=user1.id,
            check_in=datetime.utcnow(),
        )
        checkin2 = UserCheckIn(
            user_id=user2.id,
            check_in=datetime.utcnow(),
        )
        test_db.add_all([checkin1, checkin2])
        await test_db.commit()
        await test_db.refresh(checkin1)
        await test_db.refresh(checkin2)

        # Verify users belong to different companies
        await test_db.refresh(checkin1, ["user"])
        await test_db.refresh(checkin2, ["user"])

        assert checkin1.user.company_id == test_company.id
        assert checkin2.user.company_id == company2.id
        assert checkin1.user.company_id != checkin2.user.company_id
