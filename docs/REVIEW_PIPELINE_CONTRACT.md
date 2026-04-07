# Review Pipeline Contract

## Purpose

This document defines the current contract for `jw_claw/core_v2/reviewer.py`.

The review pipeline is the governance layer between planning and final output. It decides whether a task may proceed, whether it should carry warnings, and whether output should be flagged after execution.

## Current Reviewer Set

The default `ReviewPipeline` currently runs:

- `SafetyReviewer`
- `PermissionReviewer`
- `OutputReviewer`

Reviewers are ordered by priority descending.

## Stage Contract

Current stages:

- `pre_execution`
- `post_execution`

Practical expectations:

- safety review checks request content and planned step params before execution
- permission review checks domain/tool combinations before execution
- output review is meaningful only after execution and should skip content checks during pre-execution

## Blocking Contract

Only blocking reviewers can stop a task.

Current behavior:

- `SafetyReviewer` is blocking
- `PermissionReviewer` is blocking
- `OutputReviewer` is non-blocking

If a blocking reviewer returns `REJECT`:

- the pipeline returns a blocked `Result`
- task status transitions to `REJECTED`
- task error is populated
- a rejection log entry is added

## Warning Contract

Warnings do not stop execution.

Current behavior:

- warning reports are appended into `Result.review_notes`
- pre-execution and post-execution warnings may later be merged by `HarnessEngine`

This means warnings are part of the task audit trail, not just transient UI text.

## Permission Matrix Contract

The active permission matrix used by `HarnessEngine` lives in `jw_claw/core_v2/reviewer.py`.

Current task-executable tools covered there include:

- `web_search`
- `file_read`
- `shell_exec`
- `llm`
- `analysis`
- `opencli`
- `template`

When updating task-executable tools, this matrix must stay aligned with:

- executor-supported tools
- documentation in `docs/TOOL_PERMISSION_MATRIX.md`
- focused reviewer tests

## Output Review Contract

`OutputReviewer` currently checks:

- script-like HTML content
- `javascript:` references
- excessive output length
- finished tasks with no output

It should not reject the task by itself in the current rollout.

## Extensibility Contract

New reviewers may be added through `ReviewPipeline.add_reviewer(...)`.

Expected rules for new reviewers:

- define a stable `name`
- define `priority`
- declare whether they are blocking
- behave deterministically for the same task/message input

## Testing Expectation

Direct tests should cover:

- reject-level safety findings
- warning-level privacy findings
- domain/tool permission rejection
- pre-execution output-review skip behavior
- post-execution warning propagation
