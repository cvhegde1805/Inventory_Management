"""
Tests for authentication endpoints.

Covers: register, login, refresh, logout, get current user.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_refresh_token, hash_password
from app.models.user import User, UserRole


class TestRegister:
    """Tests for POST /api/v1/auth/register"""

    async def test_register_success(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "SecurePass123!",
                "role": "viewer",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["username"] == "newuser"
        assert data["role"] == "viewer"
        assert "id" in data
        assert "hashed_password" not in data

    async def test_register_admin_role(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "adminreg@example.com",
                "username": "adminreg",
                "password": "AdminPass123!",
                "role": "admin",
            },
        )
        assert response.status_code == 201
        assert response.json()["role"] == "admin"

    async def test_register_duplicate_email(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "admin@test.com",  # already exists
                "username": "anotheradmin",
                "password": "SecurePass123!",
            },
        )
        assert response.status_code == 409
        assert "Email" in response.json()["detail"]

    async def test_register_duplicate_username(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "unique@example.com",
                "username": "testadmin",  # already exists
                "password": "SecurePass123!",
            },
        )
        assert response.status_code == 409

    async def test_register_weak_password(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "weak@example.com",
                "username": "weakpass",
                "password": "password",  # no uppercase, no digit
            },
        )
        assert response.status_code == 422

    async def test_register_invalid_email(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "username": "bademail",
                "password": "SecurePass123!",
            },
        )
        assert response.status_code == 422

    async def test_register_invalid_role(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "badrole@example.com",
                "username": "badrole",
                "password": "SecurePass123!",
                "role": "superadmin",  # not a valid role
            },
        )
        assert response.status_code == 422


class TestLogin:
    """Tests for POST /api/v1/auth/login"""

    async def test_login_success(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin", "password": "AdminPass123!"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

    async def test_login_by_email(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        """Login also works with email as username field."""
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "admin@test.com", "password": "AdminPass123!"},
        )
        assert response.status_code == 200

    async def test_login_wrong_password(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin", "password": "WrongPass999!"},
        )
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "ghost", "password": "GhostPass123!"},
        )
        assert response.status_code == 401

    async def test_login_missing_fields(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin"},  # missing password
        )
        assert response.status_code == 422


class TestRefreshToken:
    """Tests for POST /api/v1/auth/refresh"""

    async def test_refresh_success(
        self, client: AsyncClient, admin_user: User, db_session: AsyncSession
    ) -> None:
        # First login to get real tokens
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin", "password": "AdminPass123!"},
        )
        refresh_token = login_resp.json()["refresh_token"]

        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        # New refresh token should differ from old one
        assert data["refresh_token"] != refresh_token

    async def test_refresh_invalid_token(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "not.a.valid.token"},
        )
        assert response.status_code == 401

    async def test_refresh_used_token_rejected(
        self, client: AsyncClient, admin_user: User
    ) -> None:
        """After rotation, old token must be rejected."""
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin", "password": "AdminPass123!"},
        )
        old_refresh = login_resp.json()["refresh_token"]

        # Use it once — gets rotated
        await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": old_refresh},
        )

        # Try to use it again — must be rejected
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": old_refresh},
        )
        assert response.status_code == 401


class TestLogout:
    """Tests for POST /api/v1/auth/logout"""

    async def test_logout_success(
        self, client: AsyncClient, admin_user: User, admin_headers: dict
    ) -> None:
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": "testadmin", "password": "AdminPass123!"},
        )
        refresh_token = login_resp.json()["refresh_token"]
        access_token = login_resp.json()["access_token"]

        response = await client.post(
            "/api/v1/auth/logout",
            json={"refresh_token": refresh_token},
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 200
        assert "logged out" in response.json()["message"]

    async def test_logout_requires_auth(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/logout",
            json={"refresh_token": "some.token"},
        )
        assert response.status_code == 401


class TestGetCurrentUser:
    """Tests for GET /api/v1/auth/me"""

    async def test_get_me_success(
        self, client: AsyncClient, admin_user: User, admin_headers: dict
    ) -> None:
        response = await client.get("/api/v1/auth/me", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testadmin"
        assert data["role"] == "admin"

    async def test_get_me_unauthenticated(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_get_me_invalid_token(self, client: AsyncClient) -> None:
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert response.status_code == 401
