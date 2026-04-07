# Formatter Contract

## Purpose

This document defines the current contract for `jw_claw/core_v2/formatter.py`.

The formatter converts a `Result` into the final response shape returned by Harness and then surfaced through AstrBot plugins.

## Current Supported Formats

The formatter currently supports:

- `plain_text`
- `markdown`
- `rich_card`
- `action`

`markdown` is the default format.

## Practical Contract

Formatting should:

- preserve the main business content
- surface review notes clearly
- keep output readable for plugin delivery
- avoid transport-specific assumptions

Formatting should not:

- re-route tasks
- modify task state
- perform business planning or execution

## Format Rules

### Plain Text

- trims blank lines
- keeps readable line-oriented output

### Markdown

- returns `（无返回内容）` for empty content
- renders error results with a visible error prefix
- prepends review notes as blockquote warnings when present

### Rich Card

- derives a lightweight title from the first line
- includes body and execution metadata
- remains string-based in the current implementation

### Action

- renders `Result.actions` into a readable action list
- falls back to result content when no actions exist

## Detection Contract

`auto_detect_format(...)` currently prefers markdown when content appears structured, markdown-like, or emoji-heavy with multiple lines.

This is a convenience heuristic, not a strict schema negotiation system.

## Mutation Contract

`Formatter.format(...)` mutates the passed `Result` object:

- `result.output_format` is updated
- `result.content` is replaced with formatted content

Callers should treat formatting as the last content-shaping step before returning a result.

## Testing Expectation

Direct tests should cover:

- review-note rendering
- action rendering
- format auto-detection for structured text
- error rendering in markdown mode
