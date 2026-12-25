"""Test that all public API classes are properly importable."""

import importlib
from pathlib import Path
import sys

import pytest


def test_task_output_import():
    """Test that TaskOutput can be imported from aurocrew."""
    from aurocrew import TaskOutput

    assert TaskOutput is not None


def test_crew_output_import():
    """Test that CrewOutput can be imported from aurocrew."""
    from aurocrew import CrewOutput

    assert CrewOutput is not None


def test_crew_base_import():
    """Test that the legacy CrewBase import remains available from aurocrew."""
    from aurocrew import CrewBase
    from aurocrew.project import CrewBase as ProjectCrewBase

    assert CrewBase is ProjectCrewBase


def test_persist_is_importable_from_every_flow_path():
    """AGENTS.md scaffolded by 1.10.0-1.15.28 taught `aurocrew.flow.flow`."""
    from aurocrew.flow import persist as from_flow
    from aurocrew.flow.flow import persist as from_flow_flow
    from aurocrew.flow.persistence import persist as from_persistence

    assert from_flow_flow is from_flow is from_persistence


def test_persist_is_in_flow_flow_star_exports():
    from aurocrew.flow import flow

    assert "persist" in flow.__all__


def test_experimental_agent_executor_attribute_still_resolves():
    """1.15.28 and earlier taught `from aurocrew.experimental import AgentExecutor`."""
    from aurocrew.agents.agent_executor import AgentExecutor
    import aurocrew.experimental as experimental

    for name in ("AgentExecutor", "CrewAgentExecutorFlow"):
        with pytest.warns(DeprecationWarning, match="aurocrew.agents.agent_executor"):
            assert getattr(experimental, name) is AgentExecutor


def test_experimental_agent_executor_module_still_imports():
    from aurocrew.agents.agent_executor import AgentExecutor, AgentExecutorState

    sys.modules.pop("aurocrew.experimental.agent_executor", None)
    with pytest.warns(DeprecationWarning, match="aurocrew.agents.agent_executor"):
        legacy = importlib.import_module("aurocrew.experimental.agent_executor")

    assert legacy.AgentExecutor is AgentExecutor
    assert legacy.AgentExecutorState is AgentExecutorState


def test_removed_crew_agent_executor_import_names_the_replacement():
    with pytest.raises(ImportError, match=r"aurocrew\.agents\.agent_executor\.AgentExecutor"):
        from aurocrew.agents import CrewAgentExecutor  # noqa: F401


def test_agent_utils_summarize_messages_keeps_its_old_argument_order(monkeypatch):
    """The replacement takes ``llm`` first; the old helper took ``messages`` first."""
    from aurocrew.llms import context_window
    from aurocrew.utilities import agent_utils

    seen = {}

    def fake_summarize(llm, messages, callbacks, verbose):
        seen.update(llm=llm, messages=messages, callbacks=callbacks, verbose=verbose)

    monkeypatch.setattr(context_window, "summarize_messages", fake_summarize)
    llm, messages, callbacks = object(), [{"role": "user", "content": "hi"}], []

    with pytest.warns(DeprecationWarning, match="llm first"):
        agent_utils.summarize_messages(messages, llm, callbacks)

    assert seen == {
        "llm": llm,
        "messages": messages,
        "callbacks": callbacks,
        "verbose": True,
    }


# Modules whose namespace `aurocrew/__init__.py` extends with base_agent's globals
# to resolve forward refs. base_agent itself is the source, so it is not listed.
REBUILT_MODULES = [
    "aurocrew.agent.core",
    "aurocrew.agents.agent_executor",
    "aurocrew.crew",
    "aurocrew.flow.flow",
    "aurocrew.state.runtime",
    "aurocrew.task",
]


@pytest.mark.parametrize("module_name", REBUILT_MODULES)
def test_rebuilt_module_keeps_its_own_identity(module_name):
    importlib.import_module("aurocrew")  # runs the namespace rebuild

    module = sys.modules[module_name]

    assert module.__name__ == module_name
    assert module.__spec__ is not None
    assert module.__spec__.name == module_name
    assert module.__file__ is not None
    parts = tuple(module_name.split("."))
    assert Path(module.__file__).with_suffix("").parts[-len(parts) :] == parts


def test_missing_name_from_flow_flow_names_flow_flow():
    with pytest.raises(
        ImportError,
        match=r"cannot import name 'does_not_exist' from 'aurocrew\.flow\.flow'",
    ):
        from aurocrew.flow.flow import does_not_exist  # noqa: F401


def test_missing_name_from_crew_names_crew():
    with pytest.raises(
        ImportError, match=r"cannot import name 'does_not_exist' from 'aurocrew\.crew'"
    ):
        from aurocrew.crew import does_not_exist  # noqa: F401


def test_namespace_rebuild_still_resolves_forward_refs():
    """Fails, where the RuntimeState tests that skip on a failed rebuild would not."""
    from aurocrew import Agent, Crew, RuntimeState, Task

    assert RuntimeState is not None
    agent = Agent(role="r", goal="g", backstory="b", llm="gpt-4o-mini")
    crew = Crew(
        agents=[agent],
        tasks=[Task(description="d", expected_output="e", agent=agent)],
    )

    restored = RuntimeState.model_validate_json(
        RuntimeState(root=[crew]).model_dump_json(),
        context={"from_checkpoint": True},
    )

    assert restored.root[0].agents[0].role == "r"
    assert restored.root[0].tasks[0].description == "d"


def test_missing_api_key_error_still_imports_from_aurocrew_llm():
    """`aurocrew.llm` re-exported it in released 1.15.34-1.15.37; the class it
    names must stay the one every provider raises."""
    from aurocrew.llm import MissingAPIKeyError as from_llm
    from aurocrew.llms.base_llm import MissingAPIKeyError

    assert from_llm is MissingAPIKeyError
