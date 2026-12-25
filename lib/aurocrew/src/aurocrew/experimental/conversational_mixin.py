"""Deprecated compatibility alias for :mod:`aurocrew.flow.conversational_mixin`."""

import sys

from aurocrew.flow import conversational_mixin as _real


sys.modules[__name__] = _real
