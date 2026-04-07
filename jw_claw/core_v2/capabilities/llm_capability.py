from __future__ import annotations

from typing import Optional

from jw_claw.tools.base import ToolResult

from ..capability_contracts import (
    CapabilityFailureKind,
    CapabilityMode,
    capability_failure_metadata,
    capability_success_metadata,
)
from ..llm_client import LLMClient, get_llm_client, MARKETING_SYSTEM_PROMPT


class LLMCapability:
    """Capability adapter around the active LLM client implementation."""

    def __init__(self, client: Optional[LLMClient] = None):
        self._client: Optional[LLMClient] = client

    @property
    def client(self) -> LLMClient:
        if self._client is None:
            self._client = get_llm_client()
        return self._client

    def set_client(self, client: LLMClient) -> None:
        self._client = client

    async def chat_result(
        self,
        user_message: str,
        system_message: str = MARKETING_SYSTEM_PROMPT,
        fallback: str = "",
        **kwargs,
    ) -> ToolResult:
        try:
            text = await self.client.chat(
                user_message,
                system_message=system_message,
                **kwargs,
            )
            return ToolResult.ok(
                text,
                metadata=capability_success_metadata(
                    capability="llm",
                    provider="llm_client",
                    status="completed",
                    mode=CapabilityMode.LIVE,
                ),
            )
        except Exception as exc:
            fallback_text = fallback or f"[LLM 调用失败: {exc}]"
            return ToolResult.ok(
                fallback_text,
                metadata=capability_failure_metadata(
                    capability="llm",
                    provider="llm_client",
                    status="llm_fallback",
                    failure_kind=CapabilityFailureKind.ERROR,
                    mode=CapabilityMode.FALLBACK,
                ),
            )

    async def chat_safe(
        self,
        user_message: str,
        system_message: str = MARKETING_SYSTEM_PROMPT,
        fallback: str = "",
        **kwargs,
    ) -> str:
        result = await self.chat_result(
            user_message,
            system_message=system_message,
            fallback=fallback,
            **kwargs,
        )
        return str(result.output)
