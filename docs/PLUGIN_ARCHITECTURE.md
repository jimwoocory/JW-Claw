# Plugin Architecture

## Principle

AstrBot plugins should stay thin. Business entrypoints may live in plugins, but routing, planning, execution, review, and persistence should move into `jw_claw`.

## Current Plugin Roles

- `data/plugins/marketing_tools`
  Marketing-domain commands for planning, copywriting, events, PR, and analytics.
- `data/plugins/marketing_opencli`
  Marketing-domain commands that emphasize research and OpenCLI-backed discovery.
- `data/plugins/openclaw_core_v2`
  Operational shell for flags, permissions, tasks, memory, and Harness-facing diagnostics.

## Harness Bridge Role

`jw_claw/astrbot/bridge.py` is the AstrBot-facing bridge layer for the new path.

Its responsibilities:

- normalize plugin command calls into raw Harness events
- invoke `HarnessEngine`
- convert `Result` objects into AstrBot-safe plain text
- expose read-only operational views for tasks, memory, and project context

## Plugin Contract

When a plugin is migrated to Harness:

1. It should delegate business execution to `HarnessAstrBotBridge`.
2. It may keep legacy fallback behavior behind flags.
3. It should avoid duplicating planning or execution logic inside plugin methods.
4. It may keep help, about, and demo text locally as UX-facing shell content.

## Feature Flags

- `OPENCLAW_JW_CLAW_HARNESS`
  Enables or disables the Harness path.
- `OPENCLAW_JW_CLAW_HARNESS_DEBUG`
  Enables route-debug output.

## Legacy Coexistence

Legacy plugin code remains valid during migration:

- legacy task and memory managers are still exposed in `openclaw_core_v2`
- legacy responses remain available when Harness is disabled
- new operational views are shown alongside legacy sections rather than replacing them

This preserves the “parallel refactor” requirement from the implementation guide.
