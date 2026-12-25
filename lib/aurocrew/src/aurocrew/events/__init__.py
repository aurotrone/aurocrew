"""Aurocrew events system for monitoring and extending agent behavior.

This module provides the event infrastructure that allows users to:
- Monitor agent, task, and crew execution
- Track memory operations and performance
- Build custom logging and analytics
- Extend Aurocrew with custom event handlers
- Declare handler dependencies for ordered execution

Event type classes are lazy-loaded on first access to avoid importing
~12 Pydantic model modules (and their transitive deps) at package init time.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any

from aurocrew.events.base_event_listener import BaseEventListener
from aurocrew.events.depends import Depends
from aurocrew.events.event_bus import aurocrew_event_bus
from aurocrew.events.handler_graph import CircularDependencyError


if TYPE_CHECKING:
    from aurocrew.events.types.agent_events import (
        AgentEvaluationCompletedEvent,
        AgentEvaluationFailedEvent,
        AgentEvaluationStartedEvent,
        AgentExecutionCompletedEvent,
        AgentExecutionErrorEvent,
        AgentExecutionStartedEvent,
        LiteAgentExecutionCompletedEvent,
        LiteAgentExecutionErrorEvent,
        LiteAgentExecutionStartedEvent,
    )
    from aurocrew.events.types.artifact_events import ArtifactCreatedEvent
    from aurocrew.events.types.checkpoint_events import (
        CheckpointBaseEvent,
        CheckpointCompletedEvent,
        CheckpointFailedEvent,
        CheckpointForkBaseEvent,
        CheckpointForkCompletedEvent,
        CheckpointForkStartedEvent,
        CheckpointPrunedEvent,
        CheckpointRestoreBaseEvent,
        CheckpointRestoreCompletedEvent,
        CheckpointRestoreFailedEvent,
        CheckpointRestoreStartedEvent,
        CheckpointStartedEvent,
    )
    from aurocrew.events.types.crew_events import (
        CrewKickoffCompletedEvent,
        CrewKickoffFailedEvent,
        CrewKickoffStartedEvent,
        CrewTestCompletedEvent,
        CrewTestFailedEvent,
        CrewTestResultEvent,
        CrewTestStartedEvent,
        CrewTrainCompletedEvent,
        CrewTrainFailedEvent,
        CrewTrainStartedEvent,
    )
    from aurocrew.events.types.flow_events import (
        ConversationMessageAddedEvent,
        ConversationRouteSelectedEvent,
        ConversationTurnCompletedEvent,
        ConversationTurnFailedEvent,
        ConversationTurnStartedEvent,
        FlowCreatedEvent,
        FlowEvent,
        FlowFailedEvent,
        FlowFinishedEvent,
        FlowPlotEvent,
        FlowStartedEvent,
        HumanFeedbackReceivedEvent,
        HumanFeedbackRequestedEvent,
        MethodExecutionFailedEvent,
        MethodExecutionFinishedEvent,
        MethodExecutionStartedEvent,
    )
    from aurocrew.events.types.knowledge_events import (
        KnowledgeQueryCompletedEvent,
        KnowledgeQueryFailedEvent,
        KnowledgeQueryStartedEvent,
        KnowledgeRetrievalCompletedEvent,
        KnowledgeRetrievalStartedEvent,
        KnowledgeSearchQueryFailedEvent,
    )
    from aurocrew.events.types.llm_events import (
        ContextWindowSummarizationCompletedEvent,
        ContextWindowSummarizationFailedEvent,
        ContextWindowSummarizationStartedEvent,
        LLMCallCompletedEvent,
        LLMCallFailedEvent,
        LLMCallStartedEvent,
        LLMStreamChunkEvent,
    )
    from aurocrew.events.types.llm_guardrail_events import (
        LLMGuardrailCompletedEvent,
        LLMGuardrailStartedEvent,
    )
    from aurocrew.events.types.logging_events import (
        AgentLogsExecutionEvent,
        AgentLogsStartedEvent,
    )
    from aurocrew.events.types.mcp_events import (
        MCPConfigFetchFailedEvent,
        MCPConnectionCompletedEvent,
        MCPConnectionFailedEvent,
        MCPConnectionStartedEvent,
        MCPToolExecutionCompletedEvent,
        MCPToolExecutionFailedEvent,
        MCPToolExecutionStartedEvent,
    )
    from aurocrew.events.types.memory_events import (
        MemoryQueryCompletedEvent,
        MemoryQueryFailedEvent,
        MemoryQueryStartedEvent,
        MemoryRetrievalCompletedEvent,
        MemoryRetrievalFailedEvent,
        MemoryRetrievalStartedEvent,
        MemorySaveCompletedEvent,
        MemorySaveFailedEvent,
        MemorySaveStartedEvent,
    )
    from aurocrew.events.types.observation_events import (
        PlanStepBudgetExhaustedEvent,
        PlanStepCompletedEvent,
        PlanStepEvent,
        PlanStepExecutionCompletedEvent,
        PlanStepExecutionFailedEvent,
        PlanStepExecutionStartedEvent,
        PlanStepStartedEvent,
    )
    from aurocrew.events.types.reasoning_events import (
        AgentReasoningCompletedEvent,
        AgentReasoningFailedEvent,
        AgentReasoningStartedEvent,
        ReasoningEvent,
    )
    from aurocrew.events.types.skill_events import (
        SkillActivatedEvent,
        SkillDiscoveryCompletedEvent,
        SkillDiscoveryStartedEvent,
        SkillEvent,
        SkillLoadFailedEvent,
        SkillLoadedEvent,
        SkillUsedEvent,
    )
    from aurocrew.events.types.task_events import (
        TaskCompletedEvent,
        TaskEvaluationEvent,
        TaskFailedEvent,
        TaskStartedEvent,
    )
    from aurocrew.events.types.tool_usage_events import (
        ToolExecutionErrorEvent,
        ToolFailureDetectedEvent,
        ToolSelectionErrorEvent,
        ToolUsageErrorEvent,
        ToolUsageEvent,
        ToolUsageFinishedEvent,
        ToolUsageStartedEvent,
        ToolValidateInputErrorEvent,
    )

_LAZY_EVENT_MAPPING: dict[str, str] = {
    "AgentEvaluationCompletedEvent": "aurocrew.events.types.agent_events",
    "AgentEvaluationFailedEvent": "aurocrew.events.types.agent_events",
    "AgentEvaluationStartedEvent": "aurocrew.events.types.agent_events",
    "AgentExecutionCompletedEvent": "aurocrew.events.types.agent_events",
    "AgentExecutionErrorEvent": "aurocrew.events.types.agent_events",
    "AgentExecutionStartedEvent": "aurocrew.events.types.agent_events",
    "LiteAgentExecutionCompletedEvent": "aurocrew.events.types.agent_events",
    "LiteAgentExecutionErrorEvent": "aurocrew.events.types.agent_events",
    "LiteAgentExecutionStartedEvent": "aurocrew.events.types.agent_events",
    "ArtifactCreatedEvent": "aurocrew.events.types.artifact_events",
    "CheckpointBaseEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointCompletedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointFailedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointForkBaseEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointForkCompletedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointForkStartedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointPrunedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointRestoreBaseEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointRestoreCompletedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointRestoreFailedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointRestoreStartedEvent": "aurocrew.events.types.checkpoint_events",
    "CheckpointStartedEvent": "aurocrew.events.types.checkpoint_events",
    "CrewKickoffCompletedEvent": "aurocrew.events.types.crew_events",
    "CrewKickoffFailedEvent": "aurocrew.events.types.crew_events",
    "CrewKickoffStartedEvent": "aurocrew.events.types.crew_events",
    "CrewTestCompletedEvent": "aurocrew.events.types.crew_events",
    "CrewTestFailedEvent": "aurocrew.events.types.crew_events",
    "CrewTestResultEvent": "aurocrew.events.types.crew_events",
    "CrewTestStartedEvent": "aurocrew.events.types.crew_events",
    "CrewTrainCompletedEvent": "aurocrew.events.types.crew_events",
    "CrewTrainFailedEvent": "aurocrew.events.types.crew_events",
    "CrewTrainStartedEvent": "aurocrew.events.types.crew_events",
    "ConversationMessageAddedEvent": "aurocrew.events.types.flow_events",
    "ConversationRouteSelectedEvent": "aurocrew.events.types.flow_events",
    "ConversationTurnCompletedEvent": "aurocrew.events.types.flow_events",
    "ConversationTurnFailedEvent": "aurocrew.events.types.flow_events",
    "ConversationTurnStartedEvent": "aurocrew.events.types.flow_events",
    "FlowCreatedEvent": "aurocrew.events.types.flow_events",
    "FlowEvent": "aurocrew.events.types.flow_events",
    "FlowFailedEvent": "aurocrew.events.types.flow_events",
    "FlowFinishedEvent": "aurocrew.events.types.flow_events",
    "FlowPlotEvent": "aurocrew.events.types.flow_events",
    "FlowStartedEvent": "aurocrew.events.types.flow_events",
    "HumanFeedbackReceivedEvent": "aurocrew.events.types.flow_events",
    "HumanFeedbackRequestedEvent": "aurocrew.events.types.flow_events",
    "MethodExecutionFailedEvent": "aurocrew.events.types.flow_events",
    "MethodExecutionFinishedEvent": "aurocrew.events.types.flow_events",
    "MethodExecutionStartedEvent": "aurocrew.events.types.flow_events",
    "KnowledgeQueryCompletedEvent": "aurocrew.events.types.knowledge_events",
    "KnowledgeQueryFailedEvent": "aurocrew.events.types.knowledge_events",
    "KnowledgeQueryStartedEvent": "aurocrew.events.types.knowledge_events",
    "KnowledgeRetrievalCompletedEvent": "aurocrew.events.types.knowledge_events",
    "KnowledgeRetrievalStartedEvent": "aurocrew.events.types.knowledge_events",
    "KnowledgeSearchQueryFailedEvent": "aurocrew.events.types.knowledge_events",
    "ContextWindowSummarizationCompletedEvent": "aurocrew.events.types.llm_events",
    "ContextWindowSummarizationFailedEvent": "aurocrew.events.types.llm_events",
    "ContextWindowSummarizationStartedEvent": "aurocrew.events.types.llm_events",
    "LLMCallCompletedEvent": "aurocrew.events.types.llm_events",
    "LLMCallFailedEvent": "aurocrew.events.types.llm_events",
    "LLMCallStartedEvent": "aurocrew.events.types.llm_events",
    "LLMStreamChunkEvent": "aurocrew.events.types.llm_events",
    "LLMGuardrailCompletedEvent": "aurocrew.events.types.llm_guardrail_events",
    "LLMGuardrailStartedEvent": "aurocrew.events.types.llm_guardrail_events",
    "AgentLogsExecutionEvent": "aurocrew.events.types.logging_events",
    "AgentLogsStartedEvent": "aurocrew.events.types.logging_events",
    "MCPConfigFetchFailedEvent": "aurocrew.events.types.mcp_events",
    "MCPConnectionCompletedEvent": "aurocrew.events.types.mcp_events",
    "MCPConnectionFailedEvent": "aurocrew.events.types.mcp_events",
    "MCPConnectionStartedEvent": "aurocrew.events.types.mcp_events",
    "MCPToolExecutionCompletedEvent": "aurocrew.events.types.mcp_events",
    "MCPToolExecutionFailedEvent": "aurocrew.events.types.mcp_events",
    "MCPToolExecutionStartedEvent": "aurocrew.events.types.mcp_events",
    "MemoryQueryCompletedEvent": "aurocrew.events.types.memory_events",
    "MemoryQueryFailedEvent": "aurocrew.events.types.memory_events",
    "MemoryQueryStartedEvent": "aurocrew.events.types.memory_events",
    "MemoryRetrievalCompletedEvent": "aurocrew.events.types.memory_events",
    "MemoryRetrievalFailedEvent": "aurocrew.events.types.memory_events",
    "MemoryRetrievalStartedEvent": "aurocrew.events.types.memory_events",
    "MemorySaveCompletedEvent": "aurocrew.events.types.memory_events",
    "MemorySaveFailedEvent": "aurocrew.events.types.memory_events",
    "MemorySaveStartedEvent": "aurocrew.events.types.memory_events",
    "PlanStepBudgetExhaustedEvent": "aurocrew.events.types.observation_events",
    "PlanStepCompletedEvent": "aurocrew.events.types.observation_events",
    "PlanStepEvent": "aurocrew.events.types.observation_events",
    "PlanStepExecutionCompletedEvent": "aurocrew.events.types.observation_events",
    "PlanStepExecutionFailedEvent": "aurocrew.events.types.observation_events",
    "PlanStepExecutionStartedEvent": "aurocrew.events.types.observation_events",
    "PlanStepStartedEvent": "aurocrew.events.types.observation_events",
    "AgentReasoningCompletedEvent": "aurocrew.events.types.reasoning_events",
    "AgentReasoningFailedEvent": "aurocrew.events.types.reasoning_events",
    "AgentReasoningStartedEvent": "aurocrew.events.types.reasoning_events",
    "ReasoningEvent": "aurocrew.events.types.reasoning_events",
    "SkillActivatedEvent": "aurocrew.events.types.skill_events",
    "SkillDiscoveryCompletedEvent": "aurocrew.events.types.skill_events",
    "SkillDiscoveryStartedEvent": "aurocrew.events.types.skill_events",
    "SkillEvent": "aurocrew.events.types.skill_events",
    "SkillLoadFailedEvent": "aurocrew.events.types.skill_events",
    "SkillLoadedEvent": "aurocrew.events.types.skill_events",
    "SkillUsedEvent": "aurocrew.events.types.skill_events",
    "TaskCompletedEvent": "aurocrew.events.types.task_events",
    "TaskEvaluationEvent": "aurocrew.events.types.task_events",
    "TaskFailedEvent": "aurocrew.events.types.task_events",
    "TaskStartedEvent": "aurocrew.events.types.task_events",
    "ToolExecutionErrorEvent": "aurocrew.events.types.tool_usage_events",
    "ToolFailureDetectedEvent": "aurocrew.events.types.tool_usage_events",
    "ToolSelectionErrorEvent": "aurocrew.events.types.tool_usage_events",
    "ToolUsageErrorEvent": "aurocrew.events.types.tool_usage_events",
    "ToolUsageEvent": "aurocrew.events.types.tool_usage_events",
    "ToolUsageFinishedEvent": "aurocrew.events.types.tool_usage_events",
    "ToolUsageStartedEvent": "aurocrew.events.types.tool_usage_events",
    "ToolValidateInputErrorEvent": "aurocrew.events.types.tool_usage_events",
}

_extension_exports: dict[str, Any] = {}


def __getattr__(name: str) -> Any:
    """Lazy import for event types and registered extensions."""
    if name in _LAZY_EVENT_MAPPING:
        module_path = _LAZY_EVENT_MAPPING[name]
        module = importlib.import_module(module_path)
        val = getattr(module, name)
        globals()[name] = val  # cache for subsequent access
        return val

    if name in _extension_exports:
        value = _extension_exports[name]
        if isinstance(value, str):
            module_path, _, attr_name = value.rpartition(".")
            if module_path:
                module = importlib.import_module(module_path)
                return getattr(module, attr_name)
            return importlib.import_module(value)
        return value

    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


__all__ = [
    "AgentEvaluationCompletedEvent",
    "AgentEvaluationFailedEvent",
    "AgentEvaluationStartedEvent",
    "AgentExecutionCompletedEvent",
    "AgentExecutionErrorEvent",
    "AgentExecutionStartedEvent",
    "AgentLogsExecutionEvent",
    "AgentLogsStartedEvent",
    "AgentReasoningCompletedEvent",
    "AgentReasoningFailedEvent",
    "AgentReasoningStartedEvent",
    "ArtifactCreatedEvent",
    "BaseEventListener",
    "CheckpointBaseEvent",
    "CheckpointCompletedEvent",
    "CheckpointFailedEvent",
    "CheckpointForkBaseEvent",
    "CheckpointForkCompletedEvent",
    "CheckpointForkStartedEvent",
    "CheckpointPrunedEvent",
    "CheckpointRestoreBaseEvent",
    "CheckpointRestoreCompletedEvent",
    "CheckpointRestoreFailedEvent",
    "CheckpointRestoreStartedEvent",
    "CheckpointStartedEvent",
    "CircularDependencyError",
    "ContextWindowSummarizationCompletedEvent",
    "ContextWindowSummarizationFailedEvent",
    "ContextWindowSummarizationStartedEvent",
    "ConversationMessageAddedEvent",
    "ConversationRouteSelectedEvent",
    "ConversationTurnCompletedEvent",
    "ConversationTurnFailedEvent",
    "ConversationTurnStartedEvent",
    "CrewKickoffCompletedEvent",
    "CrewKickoffFailedEvent",
    "CrewKickoffStartedEvent",
    "CrewTestCompletedEvent",
    "CrewTestFailedEvent",
    "CrewTestResultEvent",
    "CrewTestStartedEvent",
    "CrewTrainCompletedEvent",
    "CrewTrainFailedEvent",
    "CrewTrainStartedEvent",
    "Depends",
    "FlowCreatedEvent",
    "FlowEvent",
    "FlowFailedEvent",
    "FlowFinishedEvent",
    "FlowPlotEvent",
    "FlowStartedEvent",
    "HumanFeedbackReceivedEvent",
    "HumanFeedbackRequestedEvent",
    "KnowledgeQueryCompletedEvent",
    "KnowledgeQueryFailedEvent",
    "KnowledgeQueryStartedEvent",
    "KnowledgeRetrievalCompletedEvent",
    "KnowledgeRetrievalStartedEvent",
    "KnowledgeSearchQueryFailedEvent",
    "LLMCallCompletedEvent",
    "LLMCallFailedEvent",
    "LLMCallStartedEvent",
    "LLMGuardrailCompletedEvent",
    "LLMGuardrailStartedEvent",
    "LLMStreamChunkEvent",
    "LiteAgentExecutionCompletedEvent",
    "LiteAgentExecutionErrorEvent",
    "LiteAgentExecutionStartedEvent",
    "MCPConfigFetchFailedEvent",
    "MCPConnectionCompletedEvent",
    "MCPConnectionFailedEvent",
    "MCPConnectionStartedEvent",
    "MCPToolExecutionCompletedEvent",
    "MCPToolExecutionFailedEvent",
    "MCPToolExecutionStartedEvent",
    "MemoryQueryCompletedEvent",
    "MemoryQueryFailedEvent",
    "MemoryQueryStartedEvent",
    "MemoryRetrievalCompletedEvent",
    "MemoryRetrievalFailedEvent",
    "MemoryRetrievalStartedEvent",
    "MemorySaveCompletedEvent",
    "MemorySaveFailedEvent",
    "MemorySaveStartedEvent",
    "MethodExecutionFailedEvent",
    "MethodExecutionFinishedEvent",
    "MethodExecutionStartedEvent",
    "PlanStepBudgetExhaustedEvent",
    "PlanStepCompletedEvent",
    "PlanStepEvent",
    "PlanStepExecutionCompletedEvent",
    "PlanStepExecutionFailedEvent",
    "PlanStepExecutionStartedEvent",
    "PlanStepStartedEvent",
    "ReasoningEvent",
    "SkillActivatedEvent",
    "SkillDiscoveryCompletedEvent",
    "SkillDiscoveryStartedEvent",
    "SkillEvent",
    "SkillLoadFailedEvent",
    "SkillLoadedEvent",
    "SkillUsedEvent",
    "TaskCompletedEvent",
    "TaskEvaluationEvent",
    "TaskFailedEvent",
    "TaskStartedEvent",
    "ToolExecutionErrorEvent",
    "ToolFailureDetectedEvent",
    "ToolSelectionErrorEvent",
    "ToolUsageErrorEvent",
    "ToolUsageEvent",
    "ToolUsageFinishedEvent",
    "ToolUsageStartedEvent",
    "ToolValidateInputErrorEvent",
    "_extension_exports",
    "aurocrew_event_bus",
]
