# GenerateAurocrewAutomationTool

## Description

The GenerateAurocrewAutomationTool integrates with Aurocrew Studio API to generate complete Aurocrew automations from natural language descriptions. It translates high-level requirements into functional Aurocrew implementations and returns direct links to Studio projects.

## Environment Variables

Set your Aurocrew Personal Access Token (Aurocrew AMP > Settings > Account > Personal Access Token):

```bash
export AUROCREW_PERSONAL_ACCESS_TOKEN="your_personal_access_token_here"
export AUROCREW_PLUS_URL="https://app.aurocrew.com"  # optional
```

## Example

```python
from aurocrew_tools import GenerateAurocrewAutomationTool
from aurocrew import Agent, Task, Crew

# Initialize tool
tool = GenerateAurocrewAutomationTool()

# Generate automation
result = tool.run(
    prompt="Generate a Aurocrew automation that scrapes websites and stores data in a database",
    organization_id="org_123"  # optional but recommended
)

print(result)
# Output: Generated Aurocrew Studio project URL: https://studio.aurocrew.com/project/abc123

# Use with agent
agent = Agent(
    role="Automation Architect",
    goal="Generate Aurocrew automations",
    backstory="Expert at creating automated workflows",
    tools=[tool]
)

task = Task(
    description="Create a lead qualification automation",
    agent=agent,
    expected_output="Studio project URL"
)

crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()
```
