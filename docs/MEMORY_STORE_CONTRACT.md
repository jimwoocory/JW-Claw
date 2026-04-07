# Memory Store Contract

## Purpose

This document defines the current contract for `jw_claw/core_v2/memory_store.py`.

The memory store is the persistent lightweight memory layer used by the new Harness path and surfaced through bridge-level operational views.

## Current Role

`MemoryStore` currently supports:

- adding durable memory entries
- listing stored memories
- keyword search over stored memories
- loading persisted memories from disk on startup

It is not yet a semantic memory engine or a retrieval-augmented reasoning system.

## Storage Model

Default storage path:

- `logs/memories/`

Each memory entry is persisted as one JSON file.

Current stored fields:

- `id`
- `content`
- `source`
- `created_at`
- `importance`
- `tags`
- `metadata`
- `last_accessed_at`
- `access_count`

## Entry Contract

`MemoryEntry` is the current canonical stored shape.

Practical expectations:

- `content` is required and human-readable
- `source` explains where the memory came from, such as `manual` or `task`
- `importance` is a simple numeric ranking hint
- `tags` are optional lightweight labels
- `metadata` can hold extra structured context without changing the main schema
- `last_accessed_at` and `access_count` track lightweight lifecycle state for operational ranking

Current metadata conventions may include:

- `memory_tier`
- `promoted_at`
- `promotion_reason`
- `from_task_id`
- `task_category`
- `execution_mode`

## Ordering Contract

Current behavior:

- `list_memories()` sorts by `created_at` descending
- `search_memories()` filters by substring match on `content`
- search results are sorted by `(importance, created_at)` descending

This means listing is recency-first, while search prefers importance and then freshness.

Search also updates lifecycle metadata:

- matched entries increase `access_count`
- matched entries refresh `last_accessed_at`
- lifecycle changes are persisted back to disk

## Lifecycle Contract

`MemoryStore` now exposes lightweight lifecycle behavior rather than only raw persistence.

Current supported lifecycle APIs:

- `promote_memory(...)`
- `get_memory_status(...)`
- `get_memory_status_counts(...)`

Current status vocabulary:

- `长期沉淀候选`
- `最近活跃`
- `稳定跟进`
- `待刷新`

These statuses are heuristic and operational. They are intended for dashboards and prioritization, not for strict reasoning semantics.

## Persistence Contract

Adding a memory should:

1. create an in-memory `MemoryEntry`
2. write a JSON file immediately
3. return the generated memory id

Loading persisted memories should:

- read all valid JSON files in the store path
- skip duplicate ids already present in memory
- log warnings instead of crashing on malformed files

## Relationship To Bridge

`jw_claw/astrbot/bridge.py` currently uses `MemoryStore` for:

- `/oc2_memory`
- `/oc2_memory_search`
- `/oc2_project_context`
- dual-write support from `/oc2_memory_add`
- automatic task-to-memory capture for selected Harness marketing tasks

This makes `MemoryStore` the durable memory side of the new operational path.

Current bridge-owned auto-capture rule:

- successful high-value marketing tasks may be persisted as `source="task_auto"`
- each auto-captured memory should remain traceable through `metadata["from_task_id"]`
- the same task should not auto-capture duplicate durable memories

## Relationship To Legacy Memory

During migration, legacy memory managers still exist in `openclaw_core_v2`.

Current coexistence rule:

- legacy memory remains visible
- `MemoryStore` is the new-path persistent layer
- read views may show both at the same time
- write paths may temporarily dual-write to both systems

## Testing Expectation

Direct tests should cover:

- JSON persistence
- source filtering
- recency ordering for lists
- importance ordering for search
- restore-from-disk behavior
- access metadata updates during search
- promotion and lifecycle status behavior
- copy-safety of returned entries
