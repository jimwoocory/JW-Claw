# Capability Contract

## Purpose

This document defines the current capability-adapter contract in `jw_claw/core_v2/capabilities/`.

The capability layer exists to stop external integration details from remaining embedded only inside `Executor`.

## Current Role

Capability adapters currently wrap integration behavior for:

- search execution
- LLM client access
- LLM provider/config resolution

This means the executor can focus on step orchestration, result normalization, and task metadata, while capability adapters own transport-facing behavior.

## Current Capability Set

### `SearchCapability`

Source:

- `jw_claw/core_v2/capabilities/search_capability.py`

Current responsibilities:

- normalize OpenCLI argv shape
- prepare subprocess environment for OpenCLI
- execute OpenCLI commands with timeout handling
- recover cleanly from missing binary or timeout
- execute fallback web search

Current result contract:

- returns `ToolResult`
- uses stable metadata such as `status`, `command`, and `query`

### `LLMCapability`

Source:

- `jw_claw/core_v2/capabilities/llm_capability.py`

Current responsibilities:

- own the active LLM client reference
- expose a stable `chat_safe(...)` adapter for executor-owned generation paths
- support injected clients such as AstrBot-backed adapters
- support default client loading through the same interface

Current result contract:

- returns plain text because it wraps a client-style capability rather than a registry-style tool
- preserves the current system prompt default unless explicitly overridden

### `LLMProviderAdapter`

Source:

- `jw_claw/core_v2/capabilities/llm_provider_adapter.py`

Current responsibilities:

- parse environment overrides
- parse `data/cmd_config.json`
- choose preferred provider/model defaults
- return resolved `LLMConfig`

Current output contract:

- returns `LLMConfig`
- does not perform network calls
- does not execute chat requests itself

## Relationship To Executor

`Executor` remains the authoritative orchestrator for workflow step execution.

Current rule:

- executor owns planning-step execution semantics
- capability adapters own external integration mechanics

Examples:

- `Executor` decides a step is `opencli`
- `SearchCapability` decides how to build argv, execute the process, and shape failure metadata

- `Executor` decides a step needs LLM generation
- `LLMCapability` decides which client instance is used and how `chat_safe(...)` is invoked

## Relationship To Tool Registry

Capability adapters are not the same thing as registry tools.

Current difference:

- capability adapters are executor-facing integration helpers
- registry tools are reusable metadata/execution objects for generic lookup and inspection

This means a capability may exist even when no standalone registry abstraction has been fully aligned to it yet.

## Metadata Contract

Capability adapters should prefer structured metadata over string-only signaling.

Current examples:

- search uses statuses such as `opencli_live`, `web_live`, `missing`, `timeout`, `unavailable`
- provider resolution uses resolved `LLMConfig` rather than ad hoc dicts

Current shared metadata keys:

- `capability`
- `provider`
- `status`
- `mode`
- `live`
- `degraded`
- `failure_kind` (only on degraded/failure-shaped paths)

This supports stable task metadata such as `task.metadata["step_execution"]`.

## Migration Direction

The current direction is:

1. keep `Executor` behavior compatible
2. move transport/process/provider details into capability adapters
3. let bridge and operational views consume stable metadata rather than infer behavior from output text

Future capability work should follow the same rule:

- add the adapter first
- keep executor seams stable where possible
- add direct tests for the adapter layer
- then document the new adapter here
