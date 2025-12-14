"""
Integration tests for authentication endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from app.models import User


class TestAuthEndpoints:
    """Test authentication API endpoints."""

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert "service" in response.json()

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        assert "message" in response.json()
        assert "Chronos.work" in response.json()["message"]

    @pytest.mark.asyncio
    async def test_login_success(self, client: TestClient, test_manager: User):
        """Test successful login."""
        response = client.post(
            "/auth/login",
            json={
                "email": "manager@test.com",
                "password": "TestPassword123!",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "accessToken" in data
        assert "refreshToken" in data
        assert "user" in data
        assert data["user"]["email"] == "manager@test.com"
        assert data["user"]["role"] == "manager"

    @pytest.mark.asyncio
    async def test_login_invalid_password(self, client: TestClient, test_manager: User):
        """Test login with invalid password."""
        response = client.post(
            "/auth/login",
            json={
                "email": "manager@test.com",
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401
        assert "detail" in response.json()

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: TestClient):
        """Test login with non-existent user."""
        response = client.post(
            "/auth/login",
            json={
                "email": "nonexistent@test.com",
                "password": "TestPassword123!",
            },
        )

        assert response.status_code == 401
        assert "detail" in response.json()

    @pytest.mark.asyncio
    async def test_get_profile_authenticated(self, client: TestClient, test_manager: User):
        """Test getting profile with authentication."""
        # Login first
        login_response = client.post(
            "/auth/login",
            json={
                "email": "manager@test.com",
                "password": "TestPassword123!",
            },
        )
        access_token = login_response.json()["accessToken"]

        # Get profile
        response = client.get(
            "/auth/profile",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert response.status_code == 200
        data = response.json()

        assert data["email"] == "manager@test.com"
        assert data["name"] == "Test Manager"
        assert data["role"] == "manager"
        assert "password" not in data  # Should not expose password

    @pytest.mark.asyncio
    async def test_get_profile_unauthenticated(self, client: TestClient):
        """Test getting profile without authentication."""
        response = client.get("/auth/profile")

        assert response.status_code == 401  # Unauthorized
