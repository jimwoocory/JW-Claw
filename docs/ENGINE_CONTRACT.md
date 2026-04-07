# Engine Contract

## Purpose

This document defines the current contract for `jw_claw/core_v2/engine.py`.

`HarnessEngine` is the orchestrator that connects message adaptation, routing, planning, review, execution, formatting, and task persistence.

## Runtime Contract

Current processing flow:

1. adapt raw input into `Message`
2. run before-middleware hooks
3. route the message
4. short-circuit blocked or chat-fallback paths
5. resolve domain profile and build planning context
6. create and persist a task
7. run pre-execution review
8. execute task steps
9. run post-execution review
10. merge warnings, format output, update task store, and return

## Input Contract

`HarnessEngine.process(...)` should accept:

- dict-like API/webhook payloads
- generic raw inputs that can be adapted into `Message`
- plugin-originated command events through the bridge

The engine should not require AstrBot-specific runtime context for non-AstrBot test and replay paths.

## Result Contract

The returned `Result` should carry:

- final formatted content
- execution time
- route metadata
- domain metadata
- request id metadata

When applicable, it may also carry:

- review notes
- blocked status
- error status

For routed execution paths, the related stored `Task` now also carries execution metadata in:

- `task.metadata["step_execution"]`

This dictionary is keyed by `step_id` and records stable execution details such as:

- `tool`
- `action`
- `status`
- tool-specific execution metadata

Bridge and operational views should prefer this metadata over parsing human-readable step output.

## Task Contract

For routed execution paths, the engine should:

- create a `Task`
- store it before execution
- update it again after execution/review completes

This supports operational views, replay, and persistence.

Current task metadata written by Harness-owned layers may include:

- `plan_contract_version`
- `plan_tools`
- `step_execution`

## Chat Fallback Contract

When the router returns `CHAT` for a non-command message:

- the engine returns a success result
- metadata includes `handler=chat_fallback`
- no planned task execution is required

## Error Contract

If orchestration fails:

- the engine returns a failed `Result`
- error handlers may run
- the caller receives a stable error object instead of an uncaught exception

## Middleware Contract

The engine currently supports:

- before-middleware
- after-middleware
- error handlers

Expected behavior:

- before-middleware may short-circuit with a `Result`
- after-middleware observes the final formatted result
- error handlers should be best-effort and non-fatal

## Testing Expectation

Direct tests should cover:

- chat fallback
- block path
- batch processing
- pre/post review interaction
- task metadata and route metadata propagation
