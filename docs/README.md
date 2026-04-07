# Docs Index

## Recommended Reading Order

If you are new to the current codebase, start here:

1. `SYSTEM_OVERVIEW.md`
   Overall architecture and current runtime shape.
2. `PLUGIN_ARCHITECTURE.md`
   How AstrBot plugins are arranged in the migration.
3. `PLUGIN_CONTRACT.md`
   What plugin shells are expected to do.
4. `PLUGIN_SHARED_HELPERS.md`
   Shared plugin support layer under `data/plugins/_shared_*`.
5. `TEST_SCENARIOS.md`
   Current test layers and recommended commands.

## By Topic

### System / Architecture

- `SYSTEM_OVERVIEW.md`
- `PLUGIN_ARCHITECTURE.md`
- `PLUGIN_CONTRACT.md`
- `PLUGIN_SHARED_HELPERS.md`

### Core Harness Contracts

- `ENGINE_CONTRACT.md`
- `WORKFLOW_CONTRACT.md`
- `CAPABILITY_CONTRACT.md`
- `OPERATIONAL_QUERY_CONTRACT.md`
- `QUERYABLE_STORE_CONTRACT.md`
- `INSPECTION_REPLAY_CONTRACT.md`
- `DASHBOARD_API_CONTRACT.md`
- `ASYNC_TASK_CONTRACT.md`
- `FORMATTER_CONTRACT.md`
- `REVIEW_PIPELINE_CONTRACT.md`
- `REVIEWER_EXPORTS.md`
- `MESSAGE_SCHEMA.md`
- `MEMORY_STORE_CONTRACT.md`

### Routing / Safety / Tools

- `CORE_ROUTING_RULES.md`
- `SAFETY_RULES.md`
- `TOOL_PERMISSION_MATRIX.md`
- `TOOL_REGISTRY_CONTRACT.md`

### Testing

- `TEST_SCENARIOS.md`

## Practical Shortcuts

If you want to:

- understand the current system shape:
  read `SYSTEM_OVERVIEW.md`
- inspect capability adapters and external integration seams:
  read `CAPABILITY_CONTRACT.md`
- inspect `/oc2_*` task, memory, and project aggregations:
  read `OPERATIONAL_QUERY_CONTRACT.md`
- inspect the stable read boundary between stores and operational queries:
  read `QUERYABLE_STORE_CONTRACT.md`
- inspect replay coverage and recent-task inspection boundaries:
  read `INSPECTION_REPLAY_CONTRACT.md`
- inspect the unified structured dashboard entry point:
  read `DASHBOARD_API_CONTRACT.md`
- inspect the current async submit/run/query contract:
  read `ASYNC_TASK_CONTRACT.md`
- migrate or update a plugin:
  read `PLUGIN_CONTRACT.md` and `PLUGIN_SHARED_HELPERS.md`
- inspect routing or safety behavior:
  read `CORE_ROUTING_RULES.md` and `SAFETY_RULES.md`
- inspect test coverage:
  read `TEST_SCENARIOS.md`

## Note

These documents describe the current active architecture.

Historical planning and summary files in the repository root have been retained as archive/reference material, but the `docs/` directory should be treated as the current contract set.
