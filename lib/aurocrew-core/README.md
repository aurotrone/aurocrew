# aurocrew-core

Shared utilities used by both `aurocrew` and `aurocrew-cli`: version lookup, storage
paths, user-data helpers, telemetry, and the printer.

This package is a leaf — it has no dependency on the `aurocrew` framework — and is
pulled in transitively by `aurocrew` and `aurocrew-cli`. End users do not normally
install it directly.
