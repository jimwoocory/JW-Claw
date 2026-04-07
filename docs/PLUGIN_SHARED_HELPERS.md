# Plugin Shared Helpers

## Purpose

This document describes the shared helper layer under `data/plugins/_shared_*`.

These modules exist to reduce drift between AstrBot plugins while keeping public plugin command interfaces unchanged.

## Current Shared Modules

### `data/plugins/_shared_feature_flags.py`

Shared feature-flag state helpers used by:

- `data/plugins/openclaw_core/main.py`
- `data/plugins/openclaw_core_v2/core/feature_flags.py`

Responsibilities:

- create feature-flag storage
- enable/disable flags
- read safe status snapshots

### `data/plugins/_shared_core_state.py`

Shared legacy-style operational state layer used by:

- `data/plugins/openclaw_core/main.py`
- `data/plugins/openclaw_core_v2/core/tasks.py`
- `data/plugins/openclaw_core_v2/core/memory.py`
- `data/plugins/openclaw_core_v2/core/permissions.py`

Responsibilities:

- task dataclasses and manager
- memory dataclasses and manager
- permission dataclasses and manager
- safe copy-in / copy-out behavior

### `data/plugins/_shared_harness_bridge.py`

Shared business-command Harness switching helper used by:

- `data/plugins/marketing_tools/main.py`
- `data/plugins/marketing_opencli/main.py`

Responsibilities:

- choose Harness vs legacy fallback text
- keep plugin handlers thin
- centralize feature-flag-aware fallback behavior

### `data/plugins/_shared_marketing_legacy.py`

Shared fallback-text formatter used by:

- `data/plugins/marketing_tools/main.py`
- `data/plugins/marketing_opencli/main.py`

Responsibilities:

- build readable legacy fallback output
- preserve plugin-specific title mappings
- support multiline and inline-title variants

### `data/plugins/_shared_ops_helpers.py`

Shared operational text/rendering helpers used primarily by:

- `data/plugins/openclaw_core/main.py`
- `data/plugins/openclaw_core_v2/main.py`

Responsibilities:

- feature-flag text formatting
- permission text formatting
- command usage / prompt / error text formatting
- task and memory list rendering
- section and summary block rendering
- common operational empty-state text

## Design Rules

Shared helper modules should:

- keep plugin public command names unchanged
- avoid embedding AstrBot-specific event behavior
- avoid owning business routing or planning logic
- return plain values or plain text
- remain easy to test in isolation

Shared helper modules should not:

- replace `jw_claw` orchestration logic
- hide domain-specific decision rules that deserve to stay in the owning plugin
- introduce plugin coupling that changes user-facing command behavior

## Testing Contract

Current focused coverage includes:

- `tests/test_feature_flags.py`
- `tests/test_openclaw_core_v2_core.py`
- `tests/test_openclaw_core_legacy.py`
- `tests/test_shared_feature_flags.py`
- `tests/test_shared_core_state.py`
- `tests/test_shared_harness_bridge.py`
- `tests/test_shared_ops_helpers.py`
- `tests/test_shared_marketing_legacy.py`

These direct tests should cover both normal rendering/switching behavior and at least one boundary path such as:

- Harness enabled vs disabled selection
- shared fallback default-title handling
- helper empty-state rendering
- snapshot/copy safety for shared state holders

Any new shared helper should usually ship with a direct unit test file or an update to an existing shared-helper test file.

## Migration Guidance

When a new plugin introduces duplicated support logic:

1. verify that the logic is truly interface-stable
2. extract the behavior into `data/plugins/_shared_*`
3. keep plugin-specific labels or titles as parameters
4. add direct helper tests
5. rerun full test discovery

This keeps plugin code thin without turning shared helpers into a second orchestration layer.
