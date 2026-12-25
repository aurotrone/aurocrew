"""Deprecated: use ``aurocrew_core.token_manager`` instead."""

from __future__ import annotations

import warnings

from aurocrew_core.token_manager import TokenManager as TokenManager


__all__ = ["TokenManager"]


warnings.warn(
    "aurocrew.auth.token_manager is deprecated; import from aurocrew_core.token_manager.",
    DeprecationWarning,
    stacklevel=2,
)
