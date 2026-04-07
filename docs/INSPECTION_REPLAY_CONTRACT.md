# Inspection Replay Contract

## Purpose

This document defines the current inspection/replay contract for:

- replay case cataloging
- replay execution snapshots
- recent persisted-task inspection summaries

Source:

- `jw_claw/core_v2/inspection_replay.py`

## Current Role

`InspectionReplayService` is a structured inspection layer over:

- `ReplayManager`
- `QueryableStore`

It exists to keep replay execution and recent-task inspection on one read-oriented contract instead of leaving replay as a standalone manager with no shared inspection boundary.

## Current Snapshot Types

The service currently returns:

- `ReplayCaseCatalogSnapshot`
- `ReplayExecutionSnapshot`
- `InspectionOverviewSnapshot`

These snapshots are intended for operational inspection, future dashboard/API work, and stable testing.

## Replay Catalog Contract

Replay catalog snapshots currently expose:

- total replay case count
- domain grouping for expected replay coverage
- per-case expected route action
- per-case expected output snippets

This is intended for visibility into what replay coverage currently exists.

## Replay Execution Contract

Replay execution snapshots currently expose:

- replay success/failure
- actual task domain
- actual task status
- route action
- task id
- passed/failed check counts
- execution time
- execution error
- `step_execution` task metadata when available
- `step_trace` replay-owned ordered step snapshots

This means replay inspection now carries both:

- task execution metadata (`step_execution`)
- replay-owned ordered step snapshots (`step_trace`)

so callers do not need to reconstruct step-level replay state from task metadata alone.

## Inspection Overview Contract

Inspection overview snapshots currently aggregate:

- replay case totals
- replay domain coverage
- recent persisted task totals
- recent task domain grouping
- recent task status grouping
- recent async job totals
- recent async job status grouping
- recent async failure-kind grouping
- recent async job transition history

This is intentionally lightweight and read-only.

## Relationship To Engine And Stores

Current rule:

- `HarnessEngine` remains the execution authority
- `ReplayManager` remains the replay case persistence/execution authority
- `QueryableStore` remains the stable read facade for persisted task/memory state
- `AsyncTaskService` remains the async execution/read authority for job state and history
- `InspectionReplayService` combines replay and recent-task inspection snapshots

## Migration Direction

The current direction is:

1. keep replay execution compatible with existing `ReplayManager`
2. expose replay results through stable snapshots
3. align replay inspection with persisted-task metadata such as `step_execution`
4. reuse the same inspection layer for future dashboard or operational API endpoints

## Active Entry Point

Current real text entry point:

- `HarnessAstrBotBridge.get_inspection_overview_text(...)`
- `openclaw_core_v2` plugin command:
  - `/oc2_inspection`
