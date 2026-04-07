from __future__ import annotations

from enum import Enum
from typing import Any


class CapabilityMode(str, Enum):
    LIVE = "live"
    FALLBACK = "fallback"


class CapabilityFailureKind(str, Enum):
    MISSING = "missing"
    TIMEOUT = "timeout"
    ERROR = "error"
    EMPTY = "empty"
    UNAVAILABLE = "unavailable"


def capability_success_metadata(
    *,
    capability: str,
    provider: str,
    status: str,
    mode: CapabilityMode = CapabilityMode.LIVE,
    degraded: bool = False,
    **extra: Any,
) -> dict[str, Any]:
    return {
        "capability": capability,
        "provider": provider,
        "status": status,
        "mode": mode.value,
        "live": mode == CapabilityMode.LIVE,
        "degraded": degraded,
        **extra,
    }


def capability_failure_metadata(
    *,
    capability: str,
    provider: str,
    status: str,
    failure_kind: CapabilityFailureKind,
    mode: CapabilityMode = CapabilityMode.FALLBACK,
    degraded: bool = True,
    **extra: Any,
) -> dict[str, Any]:
    return {
        "capability": capability,
        "provider": provider,
        "status": status,
        "mode": mode.value,
        "live": False,
        "degraded": degraded,
        "failure_kind": failure_kind.value,
        **extra,
    }
