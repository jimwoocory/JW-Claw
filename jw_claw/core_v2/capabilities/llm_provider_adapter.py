from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger("jw_claw.llm_provider_adapter")

_REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CMD_CONFIG_PATH = _REPO_ROOT / "data" / "cmd_config.json"


@dataclass(frozen=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str
    timeout_seconds: int = 120
    verify_ssl: bool = True
    extra_headers: dict[str, str] = field(default_factory=dict)


class LLMProviderAdapter:
    """Resolve provider/model transport settings for Harness LLM access."""

    PREFERRED_PROVIDERS = [
        ("minimax", "MiniMax-M2.7-highspeed"),
        ("nvidia", "moonshotai/kimi-k2-instruct"),
        ("volcengine.", "doubao-seed-2.0-pro"),
    ]

    def __init__(self, cmd_config_path: Path | None = None):
        self.cmd_config_path = cmd_config_path or DEFAULT_CMD_CONFIG_PATH

    @staticmethod
    def env_truthy(name: str, default: bool = True) -> bool:
        raw = os.environ.get(name)
        if raw is None:
            return default
        return raw.strip().lower() in {"1", "true", "yes", "on"}

    @staticmethod
    def load_extra_headers() -> dict[str, str]:
        raw = os.environ.get("HARNESS_LLM_EXTRA_HEADERS", "").strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return {str(k): str(v) for k, v in parsed.items()}
        except Exception as exc:
            logger.info("Ignoring invalid HARNESS_LLM_EXTRA_HEADERS: %s", exc)
        return {}

    @staticmethod
    def load_timeout_seconds(default: int = 120) -> int:
        raw = os.environ.get("HARNESS_LLM_TIMEOUT", str(default))
        try:
            return int(raw)
        except (TypeError, ValueError):
            return default

    def load_config(self) -> LLMConfig:
        timeout_seconds = self.load_timeout_seconds()
        verify_ssl = self.env_truthy("HARNESS_LLM_VERIFY_SSL", True)
        extra_headers = self.load_extra_headers()

        env_base = os.environ.get("HARNESS_LLM_BASE_URL")
        env_key = os.environ.get("HARNESS_LLM_API_KEY")
        env_model = os.environ.get("HARNESS_LLM_MODEL")
        if env_base and env_key and env_model:
            return LLMConfig(
                base_url=env_base.rstrip("/"),
                api_key=env_key,
                model=env_model,
                timeout_seconds=timeout_seconds,
                verify_ssl=verify_ssl,
                extra_headers=extra_headers,
            )

        try:
            with open(self.cmd_config_path, encoding="utf-8-sig") as f:
                cfg = json.load(f)

            sources: dict[str, dict[str, str]] = {}
            for source in cfg.get("provider_sources", []):
                sid = source.get("id", "")
                keys = source.get("key", [])
                base = source.get("api_base", "")
                if sid and keys and base:
                    sources[sid] = {"base_url": base.rstrip("/"), "api_key": keys[0]}

            for sid, default_model in self.PREFERRED_PROVIDERS:
                if sid in sources:
                    resolved = dict(sources[sid])
                    model = env_model or default_model
                    logger.info("LLM provider: %s model: %s", sid, model)
                    return LLMConfig(
                        base_url=resolved["base_url"],
                        api_key=resolved["api_key"],
                        model=model,
                        timeout_seconds=timeout_seconds,
                        verify_ssl=verify_ssl,
                        extra_headers=extra_headers,
                    )

            if env_model:
                for source in sources.values():
                    return LLMConfig(
                        base_url=source["base_url"],
                        api_key=source["api_key"],
                        model=env_model,
                        timeout_seconds=timeout_seconds,
                        verify_ssl=verify_ssl,
                        extra_headers=extra_headers,
                    )

            for source in sources.values():
                if "127.0.0.1" not in source["base_url"] and "localhost" not in source["base_url"]:
                    return LLMConfig(
                        base_url=source["base_url"],
                        api_key=source["api_key"],
                        model="MiniMax-M2.7-highspeed",
                        timeout_seconds=timeout_seconds,
                        verify_ssl=verify_ssl,
                        extra_headers=extra_headers,
                    )

            if sources:
                first_source = next(iter(sources.values()))
                return LLMConfig(
                    base_url=first_source["base_url"],
                    api_key=first_source["api_key"],
                    model="Qwen3.5-9B-MLX-4bit",
                    timeout_seconds=timeout_seconds,
                    verify_ssl=verify_ssl,
                    extra_headers=extra_headers,
                )

        except FileNotFoundError:
            logger.info("cmd_config.json not found, using fallback LLM config")
        except Exception as exc:
            logger.info("Could not load cmd_config.json, using fallback LLM config: %s", exc)

        return LLMConfig(
            base_url="http://127.0.0.1:9192/v1",
            api_key=os.environ.get("HARNESS_LLM_FALLBACK_API_KEY", ""),
            model="Qwen3.5-9B-MLX-4bit",
            timeout_seconds=timeout_seconds,
            verify_ssl=verify_ssl,
            extra_headers=extra_headers,
        )
