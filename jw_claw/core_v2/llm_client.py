"""
LLM Client for JW-Claw Harness Engine.

Reads provider config from AstrBot's cmd_config.json and calls
OpenAI-compatible chat completion APIs. Supports env var overrides.

Priority:
  1. Env vars: HARNESS_LLM_BASE_URL + HARNESS_LLM_API_KEY + HARNESS_LLM_MODEL
  2. Auto-detect from data/cmd_config.json (uses default_provider_id)
  3. Hard fallback: local MLX at http://127.0.0.1:9192/v1
"""
from __future__ import annotations

import logging
from typing import Any

import aiohttp

from .capabilities.llm_provider_adapter import LLMConfig, LLMProviderAdapter

logger = logging.getLogger("jw_claw.llm_client")

_provider_adapter = LLMProviderAdapter()
_CMD_CONFIG_PATH = _provider_adapter.cmd_config_path

# ── marketing / domain system prompt ──────────────────────────────────────────
MARKETING_SYSTEM_PROMPT = (
    "你是 JW-Claw 专业营销 AI 助手，专注于中国汽车品牌（五菱、柳汽东风等）和新能源汽车市场。"
    "擅长小红书、抖音、微博等平台的内容策略、竞品分析和营销策划。"
    "回答要专业、具体、可执行，避免泛泛而谈。用中文回复。"
)


def _load_extra_headers() -> dict[str, str]:
    return _provider_adapter.load_extra_headers()


def _load_timeout_seconds(default: int = 120) -> int:
    return _provider_adapter.load_timeout_seconds(default)


def load_llm_config() -> LLMConfig:
    _provider_adapter.cmd_config_path = _CMD_CONFIG_PATH
    return _provider_adapter.load_config()


class LLMClient:
    """Async OpenAI-compatible chat completion client."""

    def __init__(self, config: LLMConfig | dict[str, Any] | None = None):
        if config is None:
            cfg = load_llm_config()
        elif isinstance(config, LLMConfig):
            cfg = config
        else:
            cfg = LLMConfig(**config)
        self.base_url: str = cfg.base_url
        self.api_key: str = cfg.api_key
        self.model: str = cfg.model
        self.verify_ssl: bool = cfg.verify_ssl
        self.extra_headers: dict[str, str] = dict(cfg.extra_headers)
        self._timeout = aiohttp.ClientTimeout(total=cfg.timeout_seconds)

    async def chat(
        self,
        user_message: str,
        system_message: str = MARKETING_SYSTEM_PROMPT,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """Call chat completion and return the assistant text."""
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        headers.update(self.extra_headers)
        url = f"{self.base_url}/chat/completions"
        connector = aiohttp.TCPConnector(ssl=self.verify_ssl)

        async with aiohttp.ClientSession(timeout=self._timeout, connector=connector) as session:
            async with session.post(url, json=payload, headers=headers) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    raise RuntimeError(f"LLM API error {resp.status}: {body[:200]}")
                data = await resp.json()
                choices = data.get("choices") or []
                if not choices:
                    raise RuntimeError(f"LLM returned empty choices: {data}")
                return choices[0]["message"]["content"].strip()

    async def chat_safe(
        self,
        user_message: str,
        system_message: str = MARKETING_SYSTEM_PROMPT,
        fallback: str = "",
        **kwargs,
    ) -> str:
        """Call chat, return fallback string on any error."""
        try:
            return await self.chat(user_message, system_message=system_message, **kwargs)
        except Exception as exc:
            if fallback:
                logger.info("LLM call failed, using fallback: %s", exc)
            else:
                logger.warning("LLM call failed without fallback: %s", exc)
            return fallback or f"[LLM 调用失败: {exc}]"


# module-level singleton (lazy-loaded)
_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _client
    if _client is None:
        _client = LLMClient()
    return _client
