# Task API Contract

## Purpose

`task_api.py` defines the current unified submission facade for sync and async task entrypoints.

## Service Contract

- `submit_sync(raw_event)`
- `submit_async(raw_event, metadata=None)`

## Output Shape

`TaskSubmission` currently exposes:

- `mode`
- `task_id`
- `job_id`
- `status`
- `result`

## Current Role

This layer keeps bridge/plugin entrypoints from directly choosing between `engine.process(...)` and `AsyncTaskService.submit(...)`.
