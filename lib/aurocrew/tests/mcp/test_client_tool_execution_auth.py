"""Tests for MCPClient tool execution authentication error handling."""

from unittest.mock import AsyncMock, patch

import pytest

from aurocrew.events.event_bus import aurocrew_event_bus
from aurocrew.events.types.mcp_events import MCPToolExecutionFailedEvent
from aurocrew.mcp.client import MCPClient
from aurocrew.mcp.exceptions import MCPAuthenticationError
from aurocrew.mcp.transports.base import BaseTransport, TransportType


class MockTransport(BaseTransport):
    @property
    def transport_type(self) -> TransportType:
        return TransportType.STREAMABLE_HTTP

    async def connect(self) -> "MockTransport":
        self._connected = True
        return self

    async def disconnect(self) -> None:
        self._connected = False

    async def send(self, message: object) -> None:
        raise AssertionError("the test never reaches the server")


@pytest.mark.asyncio
async def test_call_tool_result_emits_authentication_error_type():
    transport = MockTransport()
    transport._connected = True
    client = MCPClient(transport)
    client._initialized = True
    failed_events: list[MCPToolExecutionFailedEvent] = []

    with (
        patch.object(
            client,
            "_retry_operation",
            AsyncMock(side_effect=MCPAuthenticationError(401)),
        ),
        aurocrew_event_bus.scoped_handlers(),
    ):
        @aurocrew_event_bus.on(MCPToolExecutionFailedEvent)
        def _capture(_: object, event: MCPToolExecutionFailedEvent) -> None:
            failed_events.append(event)

        with pytest.raises(MCPAuthenticationError):
            await client.call_tool_result("search", {"query": "test"})

        assert aurocrew_event_bus.flush(timeout=10)

    assert len(failed_events) == 1
    assert failed_events[0].error_type == "authentication"
    assert failed_events[0].tool_name == "search"
    assert "401 Unauthorized" in failed_events[0].error
