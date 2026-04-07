# Plugin Contract

## Purpose

This document defines how AstrBot plugins should integrate with the `jw_claw` Harness path during the incremental migration.

The goal is to keep plugin code thin while moving routing, planning, execution, review, and persistence into `jw_claw`.

## Core Rule

Plugins are entry shells, not orchestration engines.

A migrated plugin should:

- collect user input from AstrBot
- delegate execution to `HarnessAstrBotBridge`
- return plain-text output back to AstrBot
- keep only local help/about/demo and lightweight fallback behavior

It should not:

- duplicate routing logic
- duplicate workflow planning logic
- embed business execution pipelines inside command handlers

Where repeated support behavior exists across plugins, prefer extracting it into `data/plugins/_shared_*` helper modules rather than re-implementing it per plugin.

## Current Bridge Surface

Primary bridge:

- `jw_claw/astrbot/bridge.py`

Current responsibilities:

- convert plugin command invocations into raw Harness events
- invoke `HarnessEngine`
- translate `Result` objects into AstrBot-safe text
- expose read-only operational views for status, route debug, tasks, memory, and project context

## Command Execution Contract

For a standard business command, a plugin method should:

1. validate whether the command has required user input
2. show local usage guidance if input is missing
3. check Harness feature-flag state if needed
4. call `HarnessAstrBotBridge.handle_command_text(command_name, prompt, event)`
5. yield `event.plain_result(...)`

This pattern is already used by:

- `data/plugins/marketing_tools/main.py`
- `data/plugins/marketing_opencli/main.py`

Shared thin-shell helpers now also exist for:

- Harness-vs-legacy bridge switching
- legacy fallback text formatting
- operational text/rendering helpers
- shared feature-flag and legacy-state helpers

See `docs/PLUGIN_SHARED_HELPERS.md` for the current shared-helper surface.

## Event Contract

Bridge callers may pass the AstrBot event object, but plugin code should not depend on Harness understanding every AstrBot-specific field.

The practical contract is:

- `command_name`
  The slash-command name, such as `mt_copy` or `mtoc_hot`
- `prompt`
  Optional user-provided free text after the command
- `event`
  Optional AstrBot event object for context passthrough

The bridge is responsible for normalizing that into the raw event shape consumed by `HarnessEngine`.

## Result Contract

Plugins should treat Harness as the owner of business results.

Expected behavior:

- business commands return a formatted plain-text result
- blocked tasks return a safe blocked message
- fallback cases remain readable and explicit
- warnings and review notes may appear in output when relevant

Plugins should avoid post-processing Harness output beyond wrapping it in `event.plain_result(...)`.

## Operational View Contract

`openclaw_core_v2` is the main operational shell for Harness views.

Its read-only bridge-facing responsibilities currently include:

- `/oc2_status`
- `/oc2_route_debug`
- `/oc2_tasks`
- `/oc2_memory`
- `/oc2_memory_search`
- `/oc2_project_context`

These commands may combine Harness views with legacy operational views during migration.

## Feature Flag Contract

Current environment flags:

- `OPENCLAW_JW_CLAW_HARNESS`
  Enables or disables the Harness path
- `OPENCLAW_JW_CLAW_HARNESS_DEBUG`
  Enables route-debug output

Plugin expectations:

- when Harness is disabled, business plugins may return a legacy template response
- when debug is disabled, route-debug commands should stop cleanly with a clear message
- help and demo pages should remain available regardless of flag state

## Legacy Coexistence Contract

Parallel migration is required by the implementation guide.

That means a plugin may temporarily keep:

- legacy template responses
- legacy task and memory managers
- side-by-side display of Harness and legacy operational data

However, migrated plugins should still route new business execution through Harness whenever the feature flag is enabled.

## OpenCLI Contract

`marketing_opencli` is now a Harness-fronted plugin, not an independent orchestration path.

The intended structure is:

- plugin command receives the request
- plugin delegates to Harness
- planner/executor decide whether to run `opencli` live
- executor may fall back to a standard search/template path when `opencli` is unavailable

This keeps live research as a tool capability, not a plugin-owned pipeline.

## Guidance For Migrating Another Plugin

When migrating a new AstrBot plugin:

1. keep help/about/demo text local
2. add a `HarnessAstrBotBridge` instance in `__init__`
3. replace business handlers with thin bridge delegation
4. keep a legacy fallback only if the command is user-facing and already deployed
5. add or update tests for bridge behavior and command help flow
6. document the plugin role in `docs/PLUGIN_ARCHITECTURE.md` if the plugin becomes part of the new path
7. if repeated plugin support behavior is extracted, document it in `docs/PLUGIN_SHARED_HELPERS.md`

## Testing Expectation

Every migrated plugin path should be covered by at least one of:

- a focused bridge test
- an engine/planner/executor test for the delegated workflow
- a smoke test covering the user-facing command path
