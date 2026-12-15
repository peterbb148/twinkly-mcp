"""Tests for the server HTTP endpoints."""

import pytest
from httpx import ASGITransport, AsyncClient
from starlette.testclient import TestClient

from twinkly_mcp.queue import command_queue
from twinkly_mcp.server import app


@pytest.fixture(autouse=True)
def clear_queue():
    """Clear the command queue before each test."""
    command_queue.clear()
    yield
    command_queue.clear()


@pytest.fixture(autouse=True)
def api_key(monkeypatch: pytest.MonkeyPatch) -> str:
    """Set an isolated API key for each server test."""
    key = "test-secret-key"
    monkeypatch.setenv("TWINKLY_API_KEY", key)
    return key


@pytest.mark.parametrize("configured_key", [None, "", "  "])
def test_startup_rejects_missing_or_blank_api_key(
    monkeypatch: pytest.MonkeyPatch, configured_key: str | None
) -> None:
    """Fail startup with a clear error for absent or blank credentials."""
    if configured_key is None:
        monkeypatch.delenv("TWINKLY_API_KEY")
    else:
        monkeypatch.setenv("TWINKLY_API_KEY", configured_key)
    with (
        pytest.raises(RuntimeError, match="Set TWINKLY_API_KEY to a nonblank value"),
        TestClient(app),
    ):
        pytest.fail("The server started without an API key")


def test_mcp_http_requires_authentication(api_key: str) -> None:
    """Require authentication before passing MCP requests to FastMCP."""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "integration-test", "version": "1"},
        },
    }
    with TestClient(app, headers={"Accept": "application/json, text/event-stream"}) as client:
        assert client.get("/health").status_code == 200
        assert client.post("/mcp", json=payload).status_code == 401
        assert (
            client.post(
                "/mcp", json=payload, headers={"Authorization": "Bearer invalid"}
            ).status_code
            == 401
        )
        response = client.post("/mcp", json=payload, headers={"Authorization": f"Bearer {api_key}"})
        assert response.status_code == 200
        assert "serverInfo" in response.text


class TestHealthEndpoint:
    """Tests for /health endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check returns healthy status."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "twinkly-mcp"

    @pytest.mark.asyncio
    async def test_health_check_no_auth_required(self, api_key):
        """Test health check doesn't require authentication."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

        assert response.status_code == 200


class TestPollEndpoint:
    """Tests for /api/commands/poll endpoint."""

    @pytest.mark.asyncio
    async def test_poll_empty_queue(self, api_key):
        """Test polling empty queue returns empty list."""
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"Authorization": f"Bearer {api_key}"},
        ) as client:
            response = await client.get("/api/commands/poll")

        assert response.status_code == 200
        data = response.json()
        assert data["commands"] == []

    @pytest.mark.asyncio
    async def test_poll_with_commands(self, api_key):
        """Test polling returns queued commands."""
        command_queue.add("twinklysay", {"text": "Hello"})
        command_queue.add("run_card", {"card_id": "clock"})

        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"Authorization": f"Bearer {api_key}"},
        ) as client:
            response = await client.get("/api/commands/poll")

        assert response.status_code == 200
        data = response.json()
        assert len(data["commands"]) == 2
        assert data["commands"][0]["type"] == "twinklysay"
        assert data["commands"][1]["type"] == "run_card"

    @pytest.mark.asyncio
    async def test_poll_with_after_param(self, api_key):
        """Test polling with after parameter."""
        cmd1 = command_queue.add("twinklysay", {"text": "First"})
        command_queue.add("twinklysay", {"text": "Second"})

        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"Authorization": f"Bearer {api_key}"},
        ) as client:
            response = await client.get(f"/api/commands/poll?after={cmd1.id}")

        assert response.status_code == 200
        data = response.json()
        assert len(data["commands"]) == 1
        assert data["commands"][0]["payload"]["text"] == "Second"

    @pytest.mark.asyncio
    async def test_poll_requires_auth(self, api_key):
        """Test poll endpoint requires authentication when API key is set."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/commands/poll")

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_poll_with_valid_auth(self, api_key):
        """Test poll endpoint accepts valid authentication."""
        command_queue.add("twinklysay", {"text": "Hello"})

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/commands/poll",
                headers={"Authorization": f"Bearer {api_key}"},
            )

        assert response.status_code == 200
        data = response.json()
        assert len(data["commands"]) == 1

    @pytest.mark.asyncio
    async def test_poll_with_invalid_auth(self, api_key):
        """Test poll endpoint rejects invalid authentication."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/commands/poll",
                headers={"Authorization": "Bearer wrong-key"},
            )

        assert response.status_code == 401
