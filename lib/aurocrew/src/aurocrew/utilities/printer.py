"""Deprecated: use ``aurocrew_core.printer`` instead."""

from __future__ import annotations

import warnings

from aurocrew_core.printer import (
    PRINTER as PRINTER,
    ColoredText as ColoredText,
    Printer as Printer,
    PrinterColor as PrinterColor,
)


__all__ = ["PRINTER", "ColoredText", "Printer", "PrinterColor"]


warnings.warn(
    "aurocrew.utilities.printer is deprecated; import from aurocrew_core.printer.",
    DeprecationWarning,
    stacklevel=2,
)
