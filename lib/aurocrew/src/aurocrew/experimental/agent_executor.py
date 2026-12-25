"""Deprecated import path for ``AgentExecutor``.

``AgentExecutor`` left ``aurocrew.experimental`` for ``aurocrew.agents.agent_executor``
in 1.15.29. This module keeps ``from aurocrew.experimental.agent_executor import
AgentExecutor`` working.
"""

from __future__ import annotations

import warnings

from aurocrew.agents.agent_executor import AgentExecutor, AgentExecutorState


warnings.warn(
    "aurocrew.experimental.agent_executor is deprecated. Import AgentExecutor "
    "and AgentExecutorState from aurocrew.agents.agent_executor instead.",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = ["AgentExecutor", "AgentExecutorState"]
