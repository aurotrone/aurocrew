"""
Aurocrew Flow Persistence.

This module provides interfaces and implementations for persisting flow states.
"""

from aurocrew_core.constants import DEFAULT_HISTORY_LIMIT, MAX_HISTORY_LIMIT
from aurocrew_core.flow_state_diff import (
    FlowStateChange,
    FlowStateDiff,
    compare_flow_states,
)

from aurocrew.flow.persistence.base import FlowPersistence, FlowStateHistoryRecord
from aurocrew.flow.persistence.decorators import persist
from aurocrew.flow.persistence.sqlite import SQLiteFlowPersistence


__all__ = [
    "DEFAULT_HISTORY_LIMIT",
    "MAX_HISTORY_LIMIT",
    "FlowPersistence",
    "FlowStateChange",
    "FlowStateDiff",
    "FlowStateHistoryRecord",
    "SQLiteFlowPersistence",
    "compare_flow_states",
    "persist",
]
