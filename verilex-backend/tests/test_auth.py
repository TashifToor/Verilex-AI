"""Authentication endpoint tests."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from core.security import hash_password
from models.user import User


@pytest.mark.asyncio
class TestAuthEndpoints:
    """Test authentication endpoints."""

    async def test_signup_success(self, client: AsyncClient):
        """Test successful user signup."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "SecurePass123!",
                "full_name": "New User",
                "company": "Test Company",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]
        assert data["data"]["user"]["email"] == "newuser@example.com"

    async def test_signup_duplicate_email(self, client: AsyncClient, test_user):
        """Test signup with duplicate email."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "email": test_user.email,
                "username": "different_user",
                "password": "SecurePass123!",
                "full_name": "Different User",
                "company": "Test Company",
            },
        )
        assert response.status_code == 409
        assert response.json()["success"] is False

    async def test_signup_duplicate_username(self, client: AsyncClient, test_user):
        """Test signup with duplicate username."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "email": "different@example.com",
                "username": test_user.username,
                "password": "SecurePass123!",
                "full_name": "Different User",
                "company": "Test Company",
            },
        )
        assert response.status_code == 409
        assert response.json()["success"] is False

    async def test_login_success(self, client: AsyncClient, test_user):
        """Test successful login."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]

    async def test_login_invalid_email(self, client: AsyncClient):
        """Test login with invalid email."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "anypassword",
            },
        )
        assert response.status_code == 401
        assert response.json()["success"] is False

    async def test_login_invalid_password(self, client: AsyncClient, test_user):
        """Test login with invalid password."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": test_user.email,
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401
        assert response.json()["success"] is False

    async def test_refresh_token(self, client: AsyncClient, test_user, access_token):
        """Test token refresh."""
        # First login to get refresh token
        login_response = await client.post(
            "/api/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword",
            },
        )
        refresh_token = login_response.json()["data"]["refresh_token"]

        # Refresh token
        response = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]

    async def test_get_current_user(self, client: AsyncClient, test_user, access_token):
        """Test getting current user info."""
        response = await client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["email"] == test_user.email

    async def test_get_current_user_unauthorized(self, client: AsyncClient):
        """Test getting current user without token."""
        response = await client.get("/api/auth/me")
        assert response.status_code == 403

    async def test_change_password_success(self, client: AsyncClient, test_user, access_token):
        """Test successful password change."""
        response = await client.post(
            "/api/auth/change-password",
            json={
                "current_password": "testpassword",
                "new_password": "NewSecurePass123!",
            },
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 200
        assert response.json()["success"] is True

    async def test_change_password_wrong_current(self, client: AsyncClient, test_user, access_token):
        """Test password change with wrong current password."""
        response = await client.post(
            "/api/auth/change-password",
            json={
                "current_password": "wrongpassword",
                "new_password": "NewSecurePass123!",
            },
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 401
        assert response.json()["success"] is False
