"""Deprecated: use ``aurocrew_core.lock_store`` instead."""

from __future__ import annotations

import warnings

from aurocrew_core.lock_store import lock as lock


__all__ = ["lock"]


warnings.warn(
    "aurocrew.utilities.lock_store is deprecated; import from aurocrew_core.lock_store.",
    DeprecationWarning,
    stacklevel=2,
)
