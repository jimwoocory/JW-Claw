# Queryable Store Contract

## Purpose

This document defines the current read-side contract between persistence stores and operational aggregation.

Source:

- `jw_claw/core_v2/queryable_store.py`

## Current Role

`QueryableStore` is a lightweight read facade over:

- `TaskStore`
- `MemoryStore`

It exists so higher-level operational code can query persisted state through one stable read boundary instead of coupling directly to multiple store implementations.

## Current Query Types

The facade currently uses two immutable query objects:

- `TaskQuery`
- `MemoryQuery`

Current supported fields:

- `limit`
- `status` for task listing
- `source` for memory listing
- `text` for substring-based search

## Read Contract

Current expectations:

- task queries load persisted task state before read operations
- text-based task queries use the task store search path
- non-text task queries use the task store list path
- text-based memory queries use the memory search path
- non-text memory queries use the memory list path

The facade is read-only. It does not own persistence writes or mutation rules.

## Relationship To Stores

Current rule:

- `TaskStore` and `MemoryStore` remain the authoritative persistence/write layers
- `QueryableStore` is the stable read boundary for operational consumers

This means new dashboard/query code should prefer `QueryableStore` over traversing both stores directly.

## Relationship To Operational Queries

`OperationalQueryService` currently consumes `QueryableStore` to build:

- task summary snapshots
- context memory snapshots
- memory summary/search snapshots
- project dashboard snapshots

This keeps read orchestration separate from view-specific aggregation.

## Migration Direction

The current direction is:

1. keep store write paths stable
2. route new operational reads through `QueryableStore`
3. keep `OperationalQueryService` focused on aggregation rather than persistence wiring
4. reuse the same read facade for future replay, dashboard API, or UI-oriented query endpoints
