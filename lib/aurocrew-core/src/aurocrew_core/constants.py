"""Constants shared by both aurocrew and aurocrew-cli."""

from __future__ import annotations

from typing import Final


AUROCREW_TRAINED_AGENTS_FILE_ENV: Final[str] = "AUROCREW_TRAINED_AGENTS_FILE"
TRAINING_DATA_FILE: Final[str] = "training_data.json"
TRAINED_AGENTS_DATA_FILE: Final[str] = "trained_agents_data.json"
PICKLE_UNSUPPORTED_MESSAGE: Final[str] = (
    "Training data in pickle format ({file_name}) is no longer supported. "
    "Loading a pickle file can execute arbitrary code, so Aurocrew now stores "
    "training data as JSON. Re-run `aurocrew train -n <iterations> -f "
    "trained_agents_data.json` to regenerate it, and do not load pickle files "
    "from sources you do not trust. Upgrade both the aurocrew CLI and the "
    "project's aurocrew dependency to the same version, since older versions "
    "still read and write pickle files."
)
KNOWLEDGE_DIRECTORY: Final[str] = "knowledge"
MAX_FILE_NAME_LENGTH: Final[int] = 255

# Paging bounds for a flow's persisted state history, shared by
# ``FlowPersistence.list_state_history`` and ``aurocrew flow states``.
DEFAULT_HISTORY_LIMIT: Final[int] = 50
MAX_HISTORY_LIMIT: Final[int] = 1000

DEFAULT_AUROCREW_ENTERPRISE_URL: Final[str] = "https://app.aurocrew.com"
AUROCREW_ENTERPRISE_DEFAULT_OAUTH2_PROVIDER: Final[str] = "workos"
AUROCREW_ENTERPRISE_DEFAULT_OAUTH2_AUDIENCE: Final[str] = (
    "client_01JNJQWBJ4SPFN3SWJM5T7BDG8"
)
AUROCREW_ENTERPRISE_DEFAULT_OAUTH2_CLIENT_ID: Final[str] = (
    "client_01JYT06R59SP0NXYGD994NFXXX"
)
AUROCREW_ENTERPRISE_DEFAULT_OAUTH2_DOMAIN: Final[str] = "login.aurocrew.com"
