# aurocrew-cli

CLI for Aurocrew — scaffold, run, deploy and manage AI agent crews without
installing the full framework.

## Installation

```bash
pip install aurocrew-cli
```

This pulls in `aurocrew-core` (shared utilities) but not the `aurocrew` framework
itself, so commands that don't need a crew loaded — `aurocrew version`,
`aurocrew login`, `aurocrew org list`, `aurocrew config *`, `aurocrew traces *`,
`aurocrew create`, `aurocrew template *` — work standalone.

Commands that load a user's crew or flow (`aurocrew run`, `aurocrew train`,
`aurocrew test`, `aurocrew chat`, `aurocrew replay`, `aurocrew reset-memories`,
`aurocrew deploy push`, `aurocrew tool publish`) require `aurocrew` to be installed
in the project's environment. They print a clear error if it is missing.

To install both at once:

```bash
pip install aurocrew[cli]
```
