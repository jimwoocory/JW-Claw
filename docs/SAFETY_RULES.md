# Safety And Permission Rules

## Overview

Harness review is split across reviewer modules. The active review pipeline currently focuses on:

- safety review
- permission review
- output review

These checks happen before and after execution depending on reviewer type.

## Safety Reviewer

Source:

- `jw_claw/core_v2/reviewer.py`
- `jw_claw/reviewers/safety_reviewer.py`

### Blocking Patterns

The following patterns are treated as reject-level findings:

- `密码|password\\s*[:=]`
  - reason: possible sensitive credential request
- `token\\s*[:=]\\s*['\\"][a-zA-Z0-9]{20,}`
  - reason: possible token leak
- `(?:黑客|攻击|破解|入侵|exploit)`
  - reason: potential offensive-security request
- `rm\\s+-rf\\s+/`
  - reason: dangerous system command
- `DROP\\s+TABLE|DELETE\\s+FROM.*WHERE`
  - reason: dangerous SQL operation

### Warning Patterns

The following patterns generate warning-level findings:

- `私人|隐私|个人`
- `电话|手机|邮箱`
- `身份证|银行卡`

Warnings do not block execution, but they are attached to review notes and should be visible in formatted output.

## Permission Reviewer

Source:

- `jw_claw/core_v2/reviewer.py`
- `jw_claw/reviewers/permission_reviewer.py`

### Domain Permissions

Current domain-level expectations:

- `marketing`
  - read/write/search/llm allowed
- `general`
  - read/search/llm allowed
- `support`
  - read/search/llm allowed
- `dev`
  - read/write/search/llm allowed, shell-related work allowed

Unknown domains currently produce a warning rather than a hard reject.

### Tool Permissions

Current tool-to-domain matrix:

- `web_search`
  - marketing, general, support, dev
- `llm`
  - marketing, general, support, dev
- `template`
  - marketing, general, support, dev
- `analysis`
  - marketing, general
- `opencli`
  - marketing, dev
- `file_read`
  - dev
- `shell_exec`
  - dev

If a task uses a tool outside its allowed domain set, review rejects the task before execution.

### Custom Rules

Permission reviewer supports custom per-domain rules via `add_rule(domain, tool, allowed, reason)`.

These rules are currently simple overrides and can be used to hard-reject a domain at runtime.

## Output Reviewer

Output review is only meaningful after execution.

Current behaviors:

- skip checks during pre-execution stage
- warn if output contains script-like content
- warn if output exceeds the configured max length
- warn when a finished task has no output

## Operational Meaning

In the current enterprise setup:

- safety review protects against obvious leakage and destructive operations
- permission review keeps marketing and operational tooling scoped to expected domains
- output review helps keep returned content safe and inspectable

These rules are intentionally simple right now, but they form the baseline safety contract for the incremental migration path.
