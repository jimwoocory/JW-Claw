from __future__ import annotations

import asyncio
import logging
import os
import shlex

from jw_claw.tools.base import ToolResult
from ..capability_contracts import (
    CapabilityFailureKind,
    CapabilityMode,
    capability_failure_metadata,
    capability_success_metadata,
)
from ..web_search import search_web

logger = logging.getLogger("jw_claw.capabilities.search")

_EXTRA_PATH_DIRS = [
    "/opt/homebrew/bin",
    "/opt/homebrew/sbin",
    "/usr/local/bin",
    os.path.expanduser("~/.local/bin"),
]


class SearchCapability:
    """Capability adapter for OpenCLI-backed and HTTP-backed search."""

    @staticmethod
    def build_subprocess_env() -> dict:
        env = os.environ.copy()
        extra = ":".join(d for d in _EXTRA_PATH_DIRS if d not in env.get("PATH", ""))
        if extra:
            env["PATH"] = extra + ":" + env.get("PATH", "")
        return env

    @staticmethod
    def build_opencli_argv(command: str) -> list[str]:
        parts = shlex.split(command)
        if len(parts) >= 3 and parts[1] == "search":
            provider = parts[0]
            action = parts[1]
            query = " ".join(parts[2:]).strip()
            if query:
                return [provider, action, query]
        return parts

    async def run_opencli(self, command: str, timeout: int = 30) -> ToolResult:
        proc = None
        try:
            argv = self.build_opencli_argv(command)
            proc = await asyncio.create_subprocess_exec(
                "opencli",
                *argv,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=self.build_subprocess_env(),
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
            if proc.returncode == 0:
                result = stdout.decode("utf-8", errors="replace").strip()
                if result:
                    return ToolResult.ok(
                        result,
                        metadata=capability_success_metadata(
                            capability="search",
                            provider="opencli",
                            status="opencli_live",
                            mode=CapabilityMode.LIVE,
                            command=command,
                        ),
                    )
                return ToolResult.fail(
                    "OpenCLI 返回空结果",
                    metadata=capability_failure_metadata(
                        capability="search",
                        provider="opencli",
                        status="empty",
                        failure_kind=CapabilityFailureKind.EMPTY,
                        command=command,
                    ),
                )
            error_text = stderr.decode("utf-8", errors="replace")[:200]
            logger.info("opencli returned non-zero exit: %s", error_text)
            return ToolResult.fail(
                error_text or "OpenCLI 执行失败",
                metadata=capability_failure_metadata(
                    capability="search",
                    provider="opencli",
                    status="error",
                    failure_kind=CapabilityFailureKind.ERROR,
                    command=command,
                ),
            )
        except FileNotFoundError:
            return ToolResult.fail(
                "OpenCLI 未安装",
                metadata=capability_failure_metadata(
                    capability="search",
                    provider="opencli",
                    status="missing",
                    failure_kind=CapabilityFailureKind.MISSING,
                    command=command,
                ),
            )
        except asyncio.TimeoutError:
            if proc is not None:
                proc.kill()
                try:
                    await proc.communicate()
                except Exception:
                    pass
            logger.info("opencli timed out after %ds", timeout)
            return ToolResult.fail(
                f"OpenCLI 执行超时（{timeout}s）",
                metadata=capability_failure_metadata(
                    capability="search",
                    provider="opencli",
                    status="timeout",
                    failure_kind=CapabilityFailureKind.TIMEOUT,
                    command=command,
                    timeout=timeout,
                ),
            )
        except Exception as exc:
            logger.warning("opencli exec error: %s", exc)
            return ToolResult.fail(
                str(exc),
                metadata=capability_failure_metadata(
                    capability="search",
                    provider="opencli",
                    status="error",
                    failure_kind=CapabilityFailureKind.ERROR,
                    command=command,
                ),
            )

    async def search_web(self, query: str, max_results: int = 5) -> ToolResult:
        result = await search_web(query, max_results=max_results)
        if result:
            return ToolResult.ok(
                result,
                metadata=capability_success_metadata(
                    capability="search",
                    provider="web_search",
                    status="web_live",
                    mode=CapabilityMode.LIVE,
                    query=query,
                ),
            )
        return ToolResult.fail(
            "所有实时搜索后端均不可用",
            metadata=capability_failure_metadata(
                capability="search",
                provider="web_search",
                status="unavailable",
                failure_kind=CapabilityFailureKind.UNAVAILABLE,
                query=query,
            ),
        )
