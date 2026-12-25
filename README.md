# Aurocrew

Aurocrew is an open-source framework for role-based multi-agent orchestration: define agents with roles, goals, and tools, compose them into crews, and let them work through tasks together.

## Features

- **Role-based agents**: each agent gets a role, a goal, and a backstory
- **Crews and tasks**: compose agents into crews that execute sequenced or parallel tasks
- **Tool integration**: give agents any Python callable, or pull from a large tool library
- **Process control**: sequential and hierarchical execution flows
- **Model agnostic**: OpenAI, Anthropic, Gemini, Ollama, and any OpenAI-compatible endpoint

## Install

```bash
git clone https://github.com/aurotrone/aurocrew.git
cd aurocrew && uv sync
uv run python -c "import aurocrew; print(aurocrew.__version__)"
```

## Quick example

```python
from aurocrew import Agent, Crew, Task

researcher = Agent(role="Researcher", goal="Find the facts", backstory="A meticulous researcher.")
writer = Agent(role="Writer", goal="Turn facts into a crisp brief", backstory="A clear writer.")

crew = Crew(agents=[researcher, writer], tasks=[...])
result = crew.kickoff()
```

## Docs

Docs sources live in `docs/`.

## License

MIT. See [LICENSE](./LICENSE).
