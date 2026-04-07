# Workflow Contract

## Purpose

This document defines the current contract for domain workflow code inside `jw_claw`.

It focuses on the marketing domain because that is the most active business path in the current enterprise rollout.

## Current Role Of Workflows

Workflows are domain-owned business templates.

They should:

- encapsulate domain-specific structure
- generate stable output shapes
- stay independent from AstrBot plugin code
- stay independent from transport-specific event models

They should not:

- own message routing
- own permission decisions
- own review logic
- directly format AstrBot replies

Those responsibilities belong to Harness layers such as router, planner, reviewer, formatter, and bridge.

## Current Marketing Workflow Set

Implemented workflows under `jw_claw/domains/marketing/workflows/`:

- `AdCopyWorkflow`
- `ProductBriefWorkflow`
- `CampaignScriptWorkflow`

These workflows currently serve as structured generation helpers rather than full autonomous execution pipelines.

## Input Contract

Each workflow currently accepts a typed dataclass input object.

Examples:

- `AdCopyWorkflowInput`
- `ProductBriefInput`
- `CampaignScriptInput`

The practical contract is:

- fields may be partially filled
- workflows must tolerate missing values
- workflows should use safe defaults when inputs are incomplete

This is important because current migration-stage planning does not always extract a fully structured brief before workflow execution.

## Output Contract

A workflow should return a dictionary with:

- a stable `workflow` name
- a primary content field such as `content`, `brief`, or `script`
- enough structured metadata for later inspection or follow-up use

Current examples:

- ad copy returns `versions` and `metadata`
- product brief returns `structured_data`
- campaign script returns `phases`, `channels`, and `kpis`

## Relationship To Planner

The planner currently decides whether a request enters a domain workflow path.

That means:

- command-to-workflow mapping belongs to domain rules and planner logic
- workflow implementation should not inspect AstrBot command syntax directly
- a workflow can assume it has already been selected for the right business intent

Current planner-owned task-step contract is now explicit rather than purely implicit.

`jw_claw/core_v2/planner.py` currently defines `planner.v1`, which includes:

- stable step ordering through `step_id`
- tool-specific required parameter checks
- reference-parameter validation for fields such as `data_ref`
- task metadata describing `plan_contract_version` and `plan_tools`

This means a workflow-facing plan is no longer just an arbitrary list of dict-like params. It is a lightweight contract checked during planning and again before execution.

## Relationship To Domain Rules

`jw_claw/domains/marketing/rules.py` currently owns:

- output-style preferences
- content guidelines
- workflow defaults
- tool preferences
- command-to-workflow mapping

This rules layer is the lightweight policy/config boundary around workflow behavior.

## Migration Guidance

When adding a new workflow:

1. create a typed input dataclass
2. implement `run(...)` with safe defaults
3. return a stable dictionary shape
4. register or document the command mapping in marketing rules if the workflow is command-addressable
5. add focused workflow tests

When adding or changing a planner step:

1. use the planner step helper instead of constructing ad hoc `PlanStep` objects
2. register required parameters in the tool contract map when the tool shape changes
3. keep reference parameters in the `step_<id>` form when chaining outputs
4. update direct planner and executor tests if the contract changes

## Testing Expectation

Each workflow should have direct tests that verify:

- incomplete input still produces usable output
- key business fields are surfaced in the returned content
- returned metadata keeps a stable shape

Planner-focused tests should also verify:

- generated tasks carry `plan_contract_version`
- required tool params are present
- invalid step contracts are rejected early

This keeps domain logic testable without needing a full end-to-end Harness run.
