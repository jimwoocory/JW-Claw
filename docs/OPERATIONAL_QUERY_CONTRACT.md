# Operational Query Contract

## Purpose

This document defines the current operational-query contract used by bridge-facing views such as:

- `/oc2_tasks`
- `/oc2_memory`
- `/oc2_memory_search`
- `/oc2_project_context`

The goal is to keep query aggregation separate from plain-text rendering so operational views can evolve without pushing more ad hoc summary logic back into `HarnessAstrBotBridge`.

## Source

- `jw_claw/core_v2/operational_queries.py`

## Current Role

`OperationalQueryService` is the current structured query layer for:

- task summary aggregation
- context-memory aggregation from persisted tasks
- durable-memory summary and search
- project dashboard aggregation across tasks and memories

It sits between:

- persistent stores such as `TaskStore` and `MemoryStore`
- bridge-level text rendering in `jw_claw/astrbot/bridge.py`

## Snapshot Contract

The service currently returns structured snapshot objects for:

- `TaskSummarySnapshot`
- `ContextMemorySnapshot`
- `MemorySummarySnapshot`
- `MemorySearchSnapshot`
- `ProjectDashboardSnapshot`

These snapshots are intended to carry:

- stable titles
- precomputed counts
- operationally useful items
- recommendation/follow-up strings

Bridge rendering should prefer these snapshots over re-querying stores directly.

## Task Query Contract

Task-oriented snapshots currently expose:

- category grouping such as `客户洞察` or `技术回退`
- execution-mode grouping such as `opencli_live` or `opencli_fallback`
- follow-up guidance for each task item
- priority lines for the highest-value operational alerts

Task execution mode should prefer `task.metadata["step_execution"]` when available.

## Memory Query Contract

Memory-oriented snapshots currently expose:

- durable-memory list items
- lifecycle status such as `最近活跃` or `长期沉淀候选`
- priority-memory lines
- search follow-up guidance

Memory status remains heuristic and operational. It is intended for prioritization and dashboards rather than strict reasoning semantics.

## Project Dashboard Contract

Project dashboard snapshots currently aggregate:

- matched customer/platform/marketing labels
- theme heat
- domain counts
- execution counts
- OpenCLI search focuses
- customer/platform focus counts
- memory lifecycle counts
- recommended next actions
- recent task items
- highlighted memory items
- recommended follow-up commands

This allows `bridge.py` to stay mostly focused on textual presentation rather than aggregation logic.

## Relationship To Bridge

Current rule:

- `OperationalQueryService` owns operational aggregation
- `HarnessAstrBotBridge` owns command/event handling and final plain-text rendering

Bridge may still contain presentation helpers, but store traversal and aggregation should move toward the query layer when possible.

## Migration Direction

The current direction is:

1. keep existing `/oc2_*` outputs stable
2. move task/memory/project aggregation into structured snapshots
3. let bridge render those snapshots
4. keep adding direct tests for query behavior before expanding bridge-level text complexity
