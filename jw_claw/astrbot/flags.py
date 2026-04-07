from __future__ import annotations

import os


def _env_flag(name: str, default: str = "true") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def is_harness_enabled() -> bool:
    return _env_flag("OPENCLAW_JW_CLAW_HARNESS", "true")


def is_harness_debug_enabled() -> bool:
    return _env_flag("OPENCLAW_JW_CLAW_HARNESS_DEBUG", "true")
