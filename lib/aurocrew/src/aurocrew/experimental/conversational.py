"""Deprecated compatibility alias for :mod:`aurocrew.flow.conversational`."""

import sys

from aurocrew.flow import conversational as _real


sys.modules[__name__] = _real
