"""Re-exports of version utilities from ``aurocrew_core.version``.

Kept as a stable import path for the CLI; new code should import from
``aurocrew_core.version`` directly.
"""

from __future__ import annotations

from collections.abc import Iterable

from aurocrew_core.version import (
    check_version as check_version,
    get_aurocrew_version as get_aurocrew_version,
    get_latest_version_from_pypi as get_latest_version_from_pypi,
    is_current_version_yanked as is_current_version_yanked,
    is_newer_version_available as is_newer_version_available,
)
from packaging.version import Version

from aurocrew_cli import __version__ as _aurocrew_cli_version


def get_aurocrew_dependency_range(current_version: str | None = None) -> str:
    """Return the supported Aurocrew dependency range for generated projects."""
    parsed_version = Version(current_version or _aurocrew_cli_version)
    return f">={parsed_version},<{parsed_version.major + 1}.0.0"


def get_aurocrew_tools_dependency(
    current_version: str | None = None, extras: Iterable[str] = ()
) -> str:
    """Return the generated-project dependency for Aurocrew with tools.

    Args:
        current_version: The Aurocrew version the range starts at; defaults to the CLI's.
        extras: Further aurocrew extras, such as a provider's SDK, listed sorted
            after ``tools``.
    """
    names = ",".join(["tools", *sorted(set(extras))])
    return f"aurocrew[{names}]{get_aurocrew_dependency_range(current_version)}"


__all__ = [
    "check_version",
    "get_aurocrew_dependency_range",
    "get_aurocrew_tools_dependency",
    "get_aurocrew_version",
    "get_latest_version_from_pypi",
    "is_current_version_yanked",
    "is_newer_version_available",
]
