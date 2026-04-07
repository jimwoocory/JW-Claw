# Reviewer Exports

## Purpose

This document explains the relationship between:

- `jw_claw/core_v2/reviewer.py`
- `jw_claw/reviewers/*`

## Current Contract

`jw_claw/core_v2/reviewer.py` is the single source of truth for reviewer behavior.

The package under `jw_claw/reviewers/` now acts as a compatibility export layer only.

That means:

- `jw_claw.reviewers.SafetyReviewer` exports the core reviewer class
- `jw_claw.reviewers.PermissionReviewer` exports the core reviewer class
- `jw_claw.reviewers.OutputReviewer` exports the core reviewer class

## Why This Exists

Earlier in the migration, reviewer logic existed in both places.

That created drift risk around:

- permission matrix updates
- pre/post execution stage handling
- output-review behavior

Using direct re-exports keeps backwards-compatible import paths without maintaining duplicate reviewer logic.

## Maintenance Rule

Any reviewer behavior change should now be made only in:

- `jw_claw/core_v2/reviewer.py`

Compatibility exports in `jw_claw/reviewers/` should remain thin and logic-free.
