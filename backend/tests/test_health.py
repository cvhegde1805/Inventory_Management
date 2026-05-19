"""Tests for health check endpoint."""

import pytest
from httpx import AsyncClient


class TestHealth:
    async def test_health_returns_200(self, client: AsyncClient) -> None:
        response = await client.get("/health")
        assert response.status_code == 200

    async def test_health_response_structure(self, client: AsyncClient) -> None:
        response = await client.get("/health")
        data = response.json()
        assert "status" in data
        assert "database" in data
        assert "version" in data
        assert "timestamp" in data

    async def test_health_no_auth_required(self, client: AsyncClient) -> None:
        """Health check must be accessible without authentication."""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] in ("healthy", "degraded")
