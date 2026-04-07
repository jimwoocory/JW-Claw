# Scheduled Task Contract

## Purpose

`scheduled_tasks.py` defines the current planning/schedule contract for JW-Claw recurring work.

## Core Types

- `ScheduleStatus`
  - `active`
  - `paused`
- `ScheduledTask`
  - `schedule_id`
  - `command_name`
  - `prompt`
  - `interval_minutes`
  - `status`
  - `next_run_at`
  - `last_run_at`
  - `run_count`

## Service Contract

- `create_schedule(...)`
- `list_schedules(...)`
- `pause_schedule(schedule_id)`
- `resume_schedule(schedule_id)`
- `mark_run(schedule_id)`

## Current Real Entry Points

- `HarnessAstrBotBridge.create_schedule_text(...)`
- `HarnessAstrBotBridge.get_schedule_summary_text(...)`
- `openclaw_core_v2` plugin commands:
  - `/oc2_schedules`
  - `/oc2_schedule_add <interval_minutes> <command>`

## Current Scope

This is the platform contract for recurring task definitions. It does not yet include a background scheduler/cron worker.
