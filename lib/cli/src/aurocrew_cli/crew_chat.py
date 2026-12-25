"""Wrapper for the crew chat command.

Delegates to ``aurocrew.utilities.crew_chat.run_chat`` when the full aurocrew
package is installed, otherwise prints a helpful error message.
"""

from __future__ import annotations

from pathlib import Path

from aurocrew_cli.run_crew import (
    _full_aurocrew_install_error,
    _is_missing_aurocrew_package,
    configured_project_json_crew,
    load_project_env,
)


def run_chat() -> None:
    try:
        from aurocrew.utilities.crew_chat import run_chat as _run_chat
    except ModuleNotFoundError as exc:
        if _is_missing_aurocrew_package(exc):
            raise _full_aurocrew_install_error() from None
        raise

    # Chat runs in the CLI's interpreter, where aurocrew's import-time
    # load_dotenv() never finds the project's .env; load it like `aurocrew run`
    # does for JSON crews so MODEL and the provider key apply.
    env_file = Path.cwd() / ".env"
    if configured_project_json_crew() is not None and env_file.exists():
        load_project_env(env_file)

    _run_chat()
