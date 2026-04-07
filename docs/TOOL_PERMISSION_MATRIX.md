# Tool Permission Matrix

## Overview

`jw_claw/reviewers/permission_reviewer.py` defines the current domain and tool access baseline for Harness tasks.

The matrix is intentionally simple. It exists to support incremental migration while keeping business-domain execution scoped to expected capabilities.

## Domain Capability Baseline

### `marketing`

- read: allowed
- write: allowed
- search: allowed
- execute_llm: allowed
- shell: not enabled

### `general`

- read: allowed
- write: denied
- search: allowed
- execute_llm: allowed
- shell: not enabled

### `support`

- read: allowed
- write: denied
- search: allowed
- execute_llm: allowed
- shell: not enabled

### `dev`

- read: allowed
- write: allowed
- search: allowed
- execute_llm: allowed
- shell: allowed

## Tool To Domain Matrix

| Tool | Marketing | General | Support | Dev | Notes |
| --- | --- | --- | --- | --- | --- |
| `web_search` | yes | yes | yes | yes | Standard search path for general discovery |
| `llm` | yes | yes | yes | yes | Structured generation and reasoning |
| `template` | yes | yes | yes | yes | Deterministic template-based output |
| `analysis` | yes | yes | no | no | Reserved for content/insight workflows |
| `opencli` | yes | no | no | yes | Live external research path |
| `file_read` | no | no | no | yes | Developer-oriented local inspection |
| `shell_exec` | no | no | no | yes | Developer-oriented command execution |

## Operational Meaning

### Marketing Domain

Marketing is currently the richest non-dev domain. It can:

- search
- use `opencli`
- run `analysis`
- produce final outputs through `llm` or `template`

This matches the current enterprise rollout focus around campaign planning, market research, automotive-client insight work, and platform trend analysis.

### General And Support Domains

`general` and `support` are intentionally narrower:

- they can search and generate output
- they cannot use `opencli`
- they cannot run dev-oriented tools
- they do not get write-oriented shell capabilities

This keeps them suitable for conversational and operational assistance without opening wider execution scope.

### Dev Domain

`dev` is the only domain that can:

- read files directly
- run shell commands
- use `opencli`

This is the current boundary between business operations and engineering operations.

## Unknown Domains

If a task domain is unknown, permission review currently returns a warning rather than a hard reject.

That warning means:

- the domain has no explicit policy yet
- the task should be reviewed before the new domain is treated as production-ready

## Custom Rule Overrides

`PermissionReviewer.add_rule(domain, tool, allowed, reason)` supports runtime overrides.

Current implementation behavior:

- custom rules are domain-scoped
- a deny rule can hard-reject execution
- the current logic does not yet enforce per-tool allow overrides in a fully granular way

This means custom rules are usable for coarse shutdown or emergency restriction, but not yet a full policy engine.

## Guidance For New Tools

When adding a new tool to Harness:

1. register the tool in the executor or tool registry
2. add the tool to `TOOL_PERMISSIONS`
3. document the intended domain scope here
4. add reviewer and executor tests

## Guidance For New Domains

When adding a new business domain:

1. define the domain in profile resolution
2. add its baseline permissions to `DOMAIN_PERMISSIONS`
3. decide whether it should access `analysis`, `opencli`, or write capabilities
4. add direct tests for permission review outcomes
