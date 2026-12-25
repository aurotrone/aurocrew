"""MCP (Model Context Protocol) client support for Aurocrew agents.

This module provides native MCP client functionality, allowing Aurocrew agents
to connect to any MCP-compliant server using various transport types.

The client classes (MCPClient, MCPToolResolver, BaseTransport, TransportType)
are loaded on first access, so importing the config and filter types stays
cheap.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any

from aurocrew.mcp.config import (
    MCPServerConfig,
    MCPServerHTTP,
    MCPServerSSE,
    MCPServerStdio,
)
from aurocrew.mcp.filters import (
    StaticToolFilter,
    ToolFilter,
    ToolFilterContext,
    create_dynamic_tool_filter,
    create_static_tool_filter,
)


if TYPE_CHECKING:
    from aurocrew.mcp.client import MCPClient
    from aurocrew.mcp.tool_resolver import MCPToolResolver
    from aurocrew.mcp.transports.base import BaseTransport, TransportType

_LAZY: dict[str, tuple[str, str]] = {
    "MCPClient": ("aurocrew.mcp.client", "MCPClient"),
    "MCPToolResolver": ("aurocrew.mcp.tool_resolver", "MCPToolResolver"),
    "BaseTransport": ("aurocrew.mcp.transports.base", "BaseTransport"),
    "TransportType": ("aurocrew.mcp.transports.base", "TransportType"),
}


def __getattr__(name: str) -> Any:
    if name in _LAZY:
        mod_path, attr = _LAZY[name]
        mod = importlib.import_module(mod_path)
        val = getattr(mod, attr)
        globals()[name] = val  # cache for subsequent access
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "BaseTransport",
    "MCPClient",
    "MCPServerConfig",
    "MCPServerHTTP",
    "MCPServerSSE",
    "MCPServerStdio",
    "MCPToolResolver",
    "StaticToolFilter",
    "ToolFilter",
    "ToolFilterContext",
    "TransportType",
    "create_dynamic_tool_filter",
    "create_static_tool_filter",
]
