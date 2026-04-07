from __future__ import annotations

from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ToolStatus(str, Enum):
    READY = "ready"
    ERROR = "error"
    DISABLED = "disabled"
    UNCONFIGURED = "unconfigured"


@dataclass
class ToolResult:
    success: bool = True
    output: Any = None
    error: str | None = None
    metadata: dict = field(default_factory=dict)
    execution_time_ms: int = 0

    @classmethod
    def ok(cls, output: Any, **kwargs) -> "ToolResult":
        return cls(success=True, output=output, **kwargs)

    @classmethod
    def fail(cls, error: str, **kwargs) -> "ToolResult":
        return cls(success=False, error=error, **kwargs)


@dataclass
class ToolInfo:
    name: str = ""
    description: str = ""
    version: str = "1.0.0"
    author: str = ""
    domain: str = "general"
    status: ToolStatus = ToolStatus.READY
    parameters: dict = field(default_factory=dict)
    permissions_required: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "author": self.author,
            "domain": self.domain,
            "status": self.status.value,
            "parameters": deepcopy(self.parameters),
            "permissions_required": list(self.permissions_required),
            "tags": list(self.tags),
        }


class BaseTool(ABC):
    name: str = ""
    description: str = ""
    version: str = "1.0.0"
    domain: str = "general"

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        pass

    def get_info(self) -> ToolInfo:
        return ToolInfo(
            name=self.name or self.__class__.__name__,
            description=self.description,
            version=self.version,
            domain=self.domain,
        )

    def validate_params(self, params: dict) -> tuple[bool, str]:
        return True, ""


class SimpleTool(BaseTool):
    def __init__(self, name: str, handler=None, description="", domain="general"):
        self.name = name
        self._handler = handler
        self.description = description
        self.domain = domain

    async def execute(self, **kwargs) -> ToolResult:
        if not self._handler:
            return ToolResult.fail(f"工具 {self.name} 未配置处理器")
        try:
            if hasattr(self._handler, "__call__"):
                import asyncio
                import inspect
                if asyncio.iscoroutinefunction(self._handler):
                    result = await self._handler(**kwargs)
                else:
                    loop = asyncio.get_event_loop()
                    result = await loop.run_in_executor(None, lambda: self._handler(**kwargs))
                return ToolResult.ok(result)
            return ToolResult.fail(f"工具 {self.name} 处理器不可调用")
        except Exception as e:
            return ToolResult.fail(str(e))
