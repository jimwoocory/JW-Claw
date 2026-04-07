# Dashboard API Contract

## Purpose

This document defines the current unified dashboard snapshot contract for future API/UI consumers.

Source:

- `jw_claw/core_v2/dashboard_api.py`

## Current Role

`DashboardAPIService` is a pure aggregation layer over:

- `OperationalQueryService`
- `InspectionReplayService`

It does not own execution, persistence, or text rendering. Its role is to expose one stable structured entry point for dashboard-style consumers.

## Current Snapshot Types

The service currently returns:

- `DashboardOverviewSnapshot`
- `DashboardWorkspaceSnapshot`
- `AsyncJobSummarySnapshot`

These snapshots are intended for:

- future UI/dashboard work
- structured API endpoints
- stable integration testing

## Overview Snapshot Contract

The overview snapshot currently combines:

- task summary
- memory summary
- project dashboard
- inspection overview

This is meant to provide one top-level operational picture without requiring callers to orchestrate multiple services themselves.

## Workspace Snapshot Contract

The workspace snapshot currently combines:

- task summary
- context memory
- project dashboard
- memory summary
- inspection overview
- replay catalog
- async job summary
- lightweight request metadata

Current metadata includes:

- `query`
- `task_limit`
- `memory_limit`
- `dashboard_contract_version`

## Relationship To Existing Layers

Current rule:

- `TaskStore` / `MemoryStore` own persistence
- `QueryableStore` owns the stable read facade
- `OperationalQueryService` owns task/memory/project aggregation
- `InspectionReplayService` owns replay/recent-task inspection aggregation
- `DashboardAPIService` owns the final dashboard-shaped combination of those snapshots

## Migration Direction

The current direction is:

1. keep QQ/AstrBot text rendering output-compatible
2. move real bridge consumers onto `DashboardAPIService` snapshots first
3. let future UI or API consumers reuse the same service
4. avoid re-embedding aggregation logic into presentation layers

## Active Consumer

Current live consumer:

- `jw_claw/astrbot/bridge.py`

`/oc2_tasks`, `/oc2_memory`, and `/oc2_project_context` now read structured dashboard/workspace snapshots through `DashboardAPIService` before rendering text output.
