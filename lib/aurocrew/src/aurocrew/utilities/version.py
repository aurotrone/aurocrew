"""Deprecated: use ``aurocrew_core.version`` instead."""

from __future__ import annotations

import warnings

from aurocrew_core.version import get_aurocrew_version as get_aurocrew_version


__all__ = ["get_aurocrew_version"]


warnings.warn(
    "aurocrew.utilities.version is deprecated; import from aurocrew_core.version.",
    DeprecationWarning,
    stacklevel=2,
)
