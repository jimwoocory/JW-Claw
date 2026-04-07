# Async Task Contract

## Goal

`async_tasks.py` defines the current async execution contract for JW-Claw. It separates "submit a task" from "run the task now" so Harness can evolve beyond only synchronous `engine.process()` calls.

## Core Types

- `AsyncJobStatus`
  Lifecycle states: `queued`, `running`, `completed`, `failed`, `cancelled`.
- `AsyncJob`
  Persisted async record with:
  - `job_id`
  - `raw_event`
  - `status`
  - `metadata`
  - `task_id`
  - `result_type`
  - `result_content`
  - `error`
  - `failure_kind`
  - `suggested_action`
  - `attempts`
  - `history`
  - timestamps

## Store Contract

- `AsyncTaskStore.store(job)`
- `AsyncTaskStore.update(job)`
- `AsyncTaskStore.get(job_id)`
- `AsyncTaskStore.list_all(limit=50, status=None)`
- `AsyncTaskStore.count(status=None)`
- `AsyncTaskStore.load_persisted()`

Persisted jobs live under `logs/async_tasks/`. Store reads are copy-safe and must not leak internal mutable references.

## Service Contract

- `AsyncTaskService.submit(raw_event, metadata=None)`
  Create a queued async job and enqueue it.
- `AsyncTaskService.run_job(job_id)`
  Execute one job through `HarnessEngine.process(...)`.
- `AsyncTaskService.start_worker()`
  Start the in-process worker loop.
- `AsyncTaskService.stop_worker()`
  Stop the in-process worker loop.
- `AsyncTaskService.get_status()`
  Return aggregate counts for operational views.
- `AsyncTaskService.cancel_job(job_id)`
  Mark a non-running job as cancelled.
- `AsyncTaskService.retry_job(job_id)`
  Requeue a failed or cancelled job.
- `AsyncTaskService.resume_job(job_id)`
  Requeue a cancelled job.

## Progress Contract

While an async job is running, the service now tracks live task progress through the Harness engine task-created hook.

Current progress metadata keys:

- `task_status`
- `current_step`
- `completed_steps`
- `total_steps`

## State History Contract

Each async job now keeps a lightweight `history` trace. Every entry contains:

- `at`
- `from_status`
- `to_status`
- `reason`
- `error`

Current transition reasons include:

- `submitted`
- `started`
- `completed`
- `result_failed`
- `exception`
- `cancelled`
- `requeued`

## Failure Guidance Contract

Failed async jobs now expose:

- `failure_kind`
- `suggested_action`

Current failure kinds are aligned to capability-style categories:

- `missing`
- `timeout`
- `error`
- `empty`
- `unavailable`

## Dashboard / Bridge Consumption

`DashboardAPIService` now consumes `AsyncTaskService` to expose an async job summary snapshot.

`HarnessAstrBotBridge.get_engine_status_text()` consumes that snapshot so async task counts are visible from a real operational entry point.

## Current Scope

This contract is intentionally minimal. It does not yet include:

- cron / recurring schedules
- step-level retry / resume
- notification delivery
- distributed workers

It is the first platform contract that makes async job submission, execution, and query state explicit.

## Active Entry Points

Current real entry points:

- `HarnessAstrBotBridge.submit_async_command(...)`
- `HarnessAstrBotBridge.get_async_job_summary_text(...)`
- `HarnessAstrBotBridge.get_async_job_detail_text(...)`
- `HarnessAstrBotBridge.get_notification_summary_text(...)`
- `openclaw_core_v2` plugin commands:
  - `/oc2_async_submit <command>`
  - `/oc2_async_tasks`
  - `/oc2_async_detail <job_id>`
  - `/oc2_async_retry <job_id>`
  - `/oc2_async_resume <job_id>`
  - `/oc2_notifications`

## Operational Query Shape

The current async operational surface supports:

- list recent jobs
- filter job list by `queued/running/completed/failed/cancelled`
- inspect one job in detail
- inspect one job's state transition history
