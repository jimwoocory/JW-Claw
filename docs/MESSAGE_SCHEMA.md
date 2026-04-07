# Message Schema

## Canonical Message Model

Harness normalizes all incoming events into `jw_claw.core_v2.schemas.message.Message`.

Key fields:

- `id`
- `content`
- `message_type`
- `source`
- `sender_id`
- `sender_name`
- `group_id`
- `channel_id`
- `metadata`

## Supported Sources

- `astrbot`
- `webhook`
- `api`
- `scheduled` (reserved in schema; not yet used by the adapter path)

## Adapter Behavior

`MessageAdapter` currently supports:

- AstrBot event objects
- dict-like webhook/API payloads
- generic fallback objects

Normalization rules:

1. AstrBot events are converted through `Message.from_astrbot_event`.
2. Dict payloads use `message`, `text`, or `content` as the message body.
3. Unknown non-dict inputs fall back to a generic API-style message rather than assuming AstrBot.
4. If the `astrbot` module is unavailable, `from_astrbot_event` degrades safely to generic message extraction.
5. Command detection is performed with a normalized slash-command regex.

## Command Semantics

Examples:

- `/mt_copy 写一条推广文案`
- `/mtoc_news 新能源汽车`
- `/oc2_project_context 柳州五菱`

`extract_command()` returns:

- command name without the leading slash
- optional remaining argument text

## Result Schema

Harness execution returns `jw_claw.core_v2.schemas.result.Result`.

Important fields:

- `result_type`
- `content`
- `output_format`
- `metadata`
- `error_message`
- `task_id`
- `review_notes`
- `actions`

## Task Schema

Planning and execution revolve around `jw_claw.core_v2.schemas.task.Task` and `PlanStep`.

Important task fields:

- `id`
- `domain`
- `intent`
- `status`
- `plan`
- `result`
- `error`
- `logs`

Each `PlanStep` records:

- `action`
- `tool`
- `params`
- `depends_on`
- `status`
- `result`
- `error`
