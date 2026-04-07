# JW-Claw System Overview

## Goal

JW-Claw is being incrementally refactored from a set of working AstrBot plugins into a layered Harness Engineering architecture. The migration keeps legacy behavior alive while moving execution, routing, review, and task recording into `jw_claw/core_v2`.

## Runtime Flow

1. AstrBot receives a message or command event.
2. Plugin entrypoints forward the request into `HarnessAstrBotBridge` when Harness is enabled.
3. `MessageAdapter` normalizes the raw event into a `Message`.
4. `HarnessEngine` routes, plans, reviews, executes, formats, and records the task.
5. Domain-specific output is returned to AstrBot as plain text.

## Core Layers

- `jw_claw/core_v2/adapters/message_adapter.py`
  Normalizes AstrBot, webhook, and dict-based events into one schema.
- `jw_claw/core_v2/router.py`
  Decides whether a request is a command workflow, direct command, or chat fallback.
- `jw_claw/core_v2/planner.py`
  Produces ordered `PlanStep` objects for each domain workflow.
- `jw_claw/core_v2/executor.py`
  Runs tools such as `llm`, `analysis`, `template`, `web_search`, and `opencli`.
- `jw_claw/core_v2/capabilities/`
  Holds reusable capability adapters so external integrations like search, LLM access, and provider/config resolution do not stay embedded only inside the executor.
- `jw_claw/core_v2/reviewer.py`
  Applies safety, permission, and output checks before and after execution.
- `jw_claw/core_v2/formatter.py`
  Converts `Result` objects into the final response format.
- `jw_claw/core_v2/task_store.py`
  Persists tasks for replay, inspection, and operational views.
- `jw_claw/core_v2/async_tasks.py`
  Defines the async submit/run/query contract above the synchronous engine.
- `jw_claw/core_v2/queryable_store.py`
  Provides a stable read-side facade for task and memory queries.
- `jw_claw/core_v2/operational_queries.py`
  Aggregates task, memory, and project snapshots for bridge-level operational views.
- `jw_claw/core_v2/inspection_replay.py`
  Aggregates replay coverage and recent-task inspection snapshots.
- `jw_claw/core_v2/dashboard_api.py`
  Combines operational and inspection snapshots into dashboard-shaped structured responses.
  These snapshots are now consumed by the AstrBot bridge for core `/oc2_*` operational views.
  Async task observation is also exposed through this layer.

## Business Focus

The current enterprise workflow is optimized around promotion-service operations:

- client project tracking
- automotive campaign research
- domestic platform monitoring
- marketing planning and content generation

High-frequency examples include customers such as 柳州五菱 and 柳汽东风, and platforms such as 小红书, 抖音, 微博, and 知乎.

## Migration Status

- Harness core skeleton is active.
- Marketing plugin entrypoints are bridged into Harness.
- OpenCLI-backed planning exists with safe fallback behavior.
- Legacy plugin paths still exist for compatibility.
- Operational views now exist for tasks, memory, and customer project context.

## Related Contracts

For the current capability-adapter boundary, read `CAPABILITY_CONTRACT.md`.

For the current async submit/run/query boundary, read `ASYNC_TASK_CONTRACT.md`.

For the current task/memory/project operational view boundary, read `OPERATIONAL_QUERY_CONTRACT.md`.

For the current read-side facade between persistence stores and operational queries, read `QUERYABLE_STORE_CONTRACT.md`.

For the current replay/inspection boundary, read `INSPECTION_REPLAY_CONTRACT.md`.

For the current dashboard aggregation boundary, read `DASHBOARD_API_CONTRACT.md`.

## Current Recommendation

Use the project in this order:

1. `/oc2_tasks`
2. `/oc2_project_context <query>`
3. `/oc2_memory_search <query>`

This matches the current bridge-level operational experience and the incremental migration strategy.
