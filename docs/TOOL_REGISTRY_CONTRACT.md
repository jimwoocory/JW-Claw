# Tool Registry Contract

## Purpose

This document describes the current tool registration model in `jw_claw`.

It is intentionally pragmatic. The current implementation uses two adjacent layers:

- executor-owned built-in handlers for core Harness execution
- registry-owned tools for reusable tool metadata and generic invocation

Both exist today and should be treated as migration-stage reality, not as a contradiction to hide.

## Current Layers

### Executor Built-ins

Source:

- `jw_claw/core_v2/executor.py`

Current built-in handlers:

- `llm`
- `web_search`
- `analysis`
- `template`
- `opencli`

These are the tools that the current planner and task execution path rely on directly.

## Registry Built-ins

Source:

- `jw_claw/tools/registry.py`

Current registry helper:

- `register_builtin_tools()`

Current registered built-ins:

- `web_search`
- `llm`
- `analysis`
- `opencli`

These are useful for:

- metadata inspection
- alias-based lookup
- generic tool execution
- future governance work outside the current executor-only path

## Practical Contract

Today, the safest rule is:

- if a workflow step is executed by `HarnessEngine`, the executor-owned handler set is authoritative
- if code is interacting with reusable tool metadata or a generic registry lookup path, `ToolRegistry` is authoritative

Related reading:

- `CAPABILITY_CONTRACT.md` for executor-facing external integration adapters
- `ENGINE_CONTRACT.md` for task metadata and execution-state propagation

This means a new core execution tool should usually be added to both places unless there is a clear reason not to.

## Registration Contract

When adding a new reusable tool:

1. define the handler behavior
2. register it in `ToolRegistry`
3. decide whether Harness execution should also support it directly in `Executor`
4. update permission rules if the tool is task-executable
5. add or update tests for registry behavior and executor behavior

## Alias Contract

The registry supports aliases.

Current expectations:

- aliases resolve to the canonical tool name
- unregistering a tool removes its aliases
- validation runs before execution

## Failure Contract

Registry execution should fail safely:

- unknown tool names raise a clear lookup error
- validation failures return `ToolResult.fail(...)`
- handler exceptions return failed tool results instead of crashing the caller

## OpenCLI Contract

`opencli` is a special case because it may be unavailable on a machine.

Current expectations:

- registry-level `opencli` execution should return a readable error string if the CLI is missing
- executor-level `opencli` execution may fall back to a template/search path depending on the workflow
- callers should treat live OpenCLI as optional capability, not guaranteed infrastructure

## Migration Direction

The long-term direction should be less duplication between executor-owned handlers and registry-owned built-ins.

For now, the contract is:

- keep the two layers consistent enough for current workflows
- document differences explicitly
- test both layers directly

Capability adapters do not replace the registry today. They sit beside it and absorb transport/process/provider details so the executor and registry do not both need to embed those mechanics.
