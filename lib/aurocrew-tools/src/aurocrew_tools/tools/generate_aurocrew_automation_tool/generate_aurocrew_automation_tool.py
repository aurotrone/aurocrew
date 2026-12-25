import os
from typing import Any

from aurocrew.tools import BaseTool, EnvVar
from pydantic import BaseModel, Field
import requests


class GenerateAurocrewAutomationToolSchema(BaseModel):
    prompt: str = Field(
        description="The prompt to generate the Aurocrew automation, e.g. 'Generate a Aurocrew automation that will scrape the website and store the data in a database.'"
    )
    organization_id: str | None = Field(
        default=None,
        description="The identifier for the Aurocrew AMP organization. If not specified, a default organization will be used.",
    )


class GenerateAurocrewAutomationTool(BaseTool):
    name: str = "Generate Aurocrew Automation"
    description: str = (
        "A tool that leverages Aurocrew Studio's capabilities to automatically generate complete Aurocrew "
        "automations based on natural language descriptions. It translates high-level requirements into "
        "functional Aurocrew implementations."
    )
    args_schema: type[BaseModel] = GenerateAurocrewAutomationToolSchema
    aurocrew_enterprise_url: str = Field(
        default_factory=lambda: os.getenv("AUROCREW_PLUS_URL", "https://app.aurocrew.com"),
        description="The base URL of Aurocrew AMP. If not provided, it will be loaded from the environment variable AUROCREW_PLUS_URL with default https://app.aurocrew.com.",
    )
    personal_access_token: str | None = Field(
        default_factory=lambda: os.getenv("AUROCREW_PERSONAL_ACCESS_TOKEN"),
        description="The user's Personal Access Token to access Aurocrew AMP API. If not provided, it will be loaded from the environment variable AUROCREW_PERSONAL_ACCESS_TOKEN.",
    )
    env_vars: list[EnvVar] = Field(
        default_factory=lambda: [
            EnvVar(
                name="AUROCREW_PERSONAL_ACCESS_TOKEN",
                description="Personal Access Token for Aurocrew Enterprise API",
                required=True,
            ),
            EnvVar(
                name="AUROCREW_PLUS_URL",
                description="Base URL for Aurocrew Enterprise API",
                required=False,
            ),
        ]
    )

    def _run(self, **kwargs: Any) -> str:
        input_data = GenerateAurocrewAutomationToolSchema(**kwargs)
        response = requests.post(  # noqa: S113
            f"{self.aurocrew_enterprise_url}/aurocrew_plus/api/v1/studio",
            headers=self._get_headers(input_data.organization_id),
            json={"prompt": input_data.prompt},
        )

        response.raise_for_status()
        studio_project_url = response.json().get("url")
        return f"Generated Aurocrew Studio project URL: {studio_project_url}"

    def _get_headers(self, organization_id: str | None = None) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.personal_access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if organization_id:
            headers["X-Aurocrew-Organization-Id"] = organization_id

        return headers
