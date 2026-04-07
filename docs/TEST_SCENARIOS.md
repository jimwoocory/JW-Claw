# Test Scenarios

## Current Test Layers

- `tests/test_jw_claw_smoke.py`
  End-to-end smoke coverage for the bridged operational path.
- `tests/test_message_adapter.py`
  Adapter normalization behavior.
- `tests/test_router.py`
  Routing behavior for command and intent matching.
- `tests/test_reviewers.py`
  Safety, permission, output-review, and pipeline behavior.
- `tests/test_planner.py`
  Workflow planning, intent extraction, and planner step-contract behavior.
- `tests/test_engine.py`
  Engine orchestration, chat fallback, blocking, batch processing, and metadata propagation.
- `tests/test_profile_resolver.py`
  Domain profile resolution, fallback, and override behavior.
- `tests/test_schemas.py`
  Message, task, and result schema contracts.
- `tests/test_formatter.py`
  Result formatting, warning rendering, and error-shape behavior.
- `tests/test_llm_client.py`
  Direct Harness LLM client config parsing and fallback behavior.
- `tests/test_llm_provider_adapter.py`
  Direct provider/config adapter behavior for env override, cmd_config resolution, and fallback selection.
- `tests/test_llm_capability.py`
  Direct LLM capability adapter behavior for injected and default client usage.
- `tests/test_executor.py`
  Step execution, dependency handling, step-contract enforcement, and OpenCLI live/fallback behavior.
- `tests/test_search_capability.py`
  Direct search capability behavior for OpenCLI argv shaping and search-backend fallback semantics.
- `tests/test_task_store.py`
  Task persistence, search, and cleanup behavior.
- `tests/test_async_tasks.py`
  Async job submit/run/worker/persistence behavior over the Harness engine.
- `tests/test_tools.py`
  Tool registry behavior, alias resolution, built-in registration, and validation failure handling.
- `tests/test_workflows.py`
  Marketing workflow output contracts, input defaults, and marketing rules behavior.
- `tests/test_replay.py`
  Replay-case persistence, loading, Harness-backed replay execution, and step-trace snapshot behavior.
- `tests/test_memory_store.py`
  Durable memory persistence, ordering, filtering, search, lifecycle state, and restore behavior.
- `tests/test_operational_queries.py`
  Direct operational-query snapshot behavior for task, memory, and project views.
- `tests/test_queryable_store.py`
  Direct read-facade behavior across task and memory stores.
- `tests/test_inspection_replay.py`
  Direct replay-catalog, replay-execution, step-trace, and recent-task inspection snapshot behavior.
- `tests/test_dashboard_api.py`
  Direct unified dashboard snapshot behavior across operational, inspection, and async-job sections.
- `tests/test_astrbot_flags.py`
  Direct Harness feature-flag environment parsing for AstrBot bridge entry points.
- `tests/test_reviewer_exports.py`
  Compatibility reviewer exports point to the core reviewer implementations.
- `tests/test_feature_flags.py`
  Shared and plugin-level feature-flag snapshot and toggle behavior.
- `tests/test_openclaw_core_v2_core.py`
  Shared v2 operational manager copy-safety behavior.
- `tests/test_openclaw_core_legacy.py`
  Legacy operational manager copy-safety behavior under AstrBot stubs.
- `tests/test_openclaw_core_plugin.py`
  Legacy `openclaw_core` plugin-shell help/about/demo output, flags/perms/task-memory actions, prompts, mode validation, and task-memory rendering.
- `tests/test_openclaw_core_v2_plugin.py`
  Plugin-shell behavior for help/about/demo output, status/route-debug prompts, async-task commands, flags/perms/task-memory actions, project-context prompts, and mixed Harness/legacy task-memory-search rendering rules.
- `tests/test_shared_harness_bridge.py`
  Shared Harness-vs-legacy bridge switching behavior.
- `tests/test_shared_feature_flags.py`
  Direct shared feature-flag helper behavior, environment defaults, and safe snapshot semantics.
- `tests/test_shared_core_state.py`
  Direct shared task/memory/permission manager behavior and filtering semantics.
- `tests/test_shared_ops_helpers.py`
  Shared operational text, prompt, summary, empty-state, and list-rendering helper behavior.
- `tests/test_shared_marketing_legacy.py`
  Shared marketing legacy fallback formatting behavior.
- `tests/test_marketing_plugins.py`
  Plugin-specific marketing fallback title mappings, Harness-vs-legacy command routing, OpenCLI availability probe behavior, and help/about/guide/demo shell output.
- `tests/test_openclaw_connector_plugin.py`
  `openclaw_connector` plugin-shell prompts, initialization, reply/error rendering, and connector session invocation behavior.

## Priority Scenarios

### Adapter

- dict payload becomes a normalized `Message`
- slash command is detected consistently
- generic payloads still produce usable `content`

### Router

- marketing commands route to `domain_workflow`
- blocked patterns stop execution early
- free-form marketing text routes to the marketing domain

### Reviewers

- dangerous input is rejected
- privacy-related input creates warnings
- unauthorized tool/domain combinations are rejected

### Smoke

- Harness processes a marketing request successfully
- pre/post review notes propagate correctly
- OpenCLI planning falls back safely when unavailable
- task, memory, and project views remain readable and actionable
- OpenCLI execution status remains traceable through task execution metadata

## Recommended Commands

Run all current tests:

```bash
PYTHONPYCACHEPREFIX=/tmp/pycache python3 -m unittest discover -s tests
```

Run smoke only:

```bash
PYTHONPYCACHEPREFIX=/tmp/pycache python3 -m unittest tests.test_jw_claw_smoke
```

## Next Testing Work

Current baseline:

- core Harness layers now have direct focused tests
- capability adapters now have direct focused tests for search, LLM access, and provider/config resolution
- operational query snapshots now have direct focused tests for task, memory, and project aggregation
- queryable-store reads now have direct focused tests for shared task/memory query behavior
- inspection/replay snapshots now have direct focused tests for replay coverage and recent-task inspection
- dashboard API snapshots now have direct focused tests for unified structured dashboard aggregation
- replay persistence and sample replay cases are in place
- `data/plugins/_shared_*` helpers now have direct unit coverage
- smoke tests remain as end-to-end guards rather than carrying most detailed assertions
- planner and executor now share a lightweight step/tool contract
- durable memory now includes lifecycle and auto-captured task-memory behavior
- async task submit/run/query behavior now has direct focused tests

Next high-value additions:

- add direct tests for any newly introduced domain workflows before they expand smoke coverage
- add more persisted replay cases when new business command families are migrated
- keep shared plugin helpers under direct unit coverage as more plugin logic is consolidated
- expand plugin-facing bridge tests when new `/oc2_*`, `/mt_*`, or `/mtoc_*` command paths are added
