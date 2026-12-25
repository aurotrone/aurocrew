import os

from aurocrew.context import get_platform_integration_token as get_context_token


def get_platform_integration_token() -> str:
    """Get the Platform integration token for the current context.

    The token set with ``aurocrew.context.platform_context`` comes first, then the
    ``AUROCREW_ENTERPRISE_ACTION_AUTH_TOKEN`` and
    ``AUROCREW_PLATFORM_INTEGRATION_TOKEN`` environment variables.
    """
    token = get_context_token() or os.getenv("AUROCREW_PLATFORM_INTEGRATION_TOKEN", "")
    if not token:
        raise ValueError(
            "No Enterprise Action Auth Token found, please set the "
            "AUROCREW_ENTERPRISE_ACTION_AUTH_TOKEN environment variable"
        )
    return token
