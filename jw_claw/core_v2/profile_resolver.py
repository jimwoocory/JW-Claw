from __future__ import annotations

import logging
import os
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger("jw_claw.profile_resolver")

_PROFILES_DIR = Path(__file__).resolve().parents[1] / "profiles"


@dataclass
class DomainProfile:
    name: str = ""
    display_name: str = ""
    description: str = ""
    system_prompt: str = ""
    tools_allowed: list[str] = field(default_factory=list)
    tools_denied: list[str] = field(default_factory=list)
    max_steps: int = 10
    timeout_seconds: int = 120
    requires_auth: bool = False
    output_format: str = "markdown"
    custom_settings: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "display_name": self.display_name,
            "description": self.description,
            "tools_allowed": list(self.tools_allowed),
            "tools_denied": list(self.tools_denied),
            "max_steps": self.max_steps,
            "timeout_seconds": self.timeout_seconds,
            "requires_auth": self.requires_auth,
            "output_format": self.output_format,
            "custom_settings": deepcopy(self.custom_settings),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DomainProfile":
        return cls(
            name=data.get("name", ""),
            display_name=data.get("display_name", ""),
            description=data.get("description", ""),
            system_prompt=data.get("system_prompt", ""),
            tools_allowed=list(data.get("tools_allowed", [])),
            tools_denied=list(data.get("tools_denied", [])),
            max_steps=int(data.get("max_steps", 10)),
            timeout_seconds=int(data.get("timeout_seconds", 120)),
            requires_auth=bool(data.get("requires_auth", False)),
            output_format=data.get("output_format", "markdown"),
            custom_settings=dict(data.get("custom_settings", {})),
        )


# ── Built-in fallback profiles (used if YAML files are missing) ──────────────
_BUILTIN_PROFILES: dict[str, DomainProfile] = {
    "general": DomainProfile(
        name="general",
        display_name="通用助手",
        description="默认的通用对话助手配置",
        system_prompt="你是一个友好、专业的 AI 助手。帮助用户解答问题、提供建议。",
        tools_allowed=["llm", "web_search"],
        max_steps=5,
        output_format="markdown",
    ),
    "marketing": DomainProfile(
        name="marketing",
        display_name="营销助手",
        description="专业的营销策划和内容生成助手",
        system_prompt=(
            "你是一个专业的营销 AI 助手，具备热点策划、竞品分析、"
            "文案生成、活动策划、公关管理、数据分析等能力。"
            "回复时使用结构化格式，包含清晰的步骤和建议。"
        ),
        tools_allowed=["llm", "web_search", "analysis", "template", "opencli", "analyze_and_generate"],
        max_steps=10,
        timeout_seconds=180,
        output_format="markdown",
        custom_settings={
            "default_workflow": "marketing_response",
            "enable_opencli_search": True,
        },
    ),
    "support": DomainProfile(
        name="support",
        display_name="客服助手",
        description="客户服务与技术支持配置",
        system_prompt="你是一个专业的客服助手。耐心倾听用户问题，提供清晰解决方案。",
        tools_allowed=["llm", "web_search"],
        max_steps=5,
        output_format="plain_text",
    ),
    "dev": DomainProfile(
        name="dev",
        display_name="开发助手",
        description="开发者工具和代码辅助配置",
        system_prompt="你是一个开发助手。帮助处理代码、部署、调试等技术任务。",
        tools_allowed=["llm", "web_search", "shell_exec", "file_read", "analysis"],
        max_steps=15,
        timeout_seconds=300,
        requires_auth=True,
        output_format="markdown",
    ),
}


def _load_yaml_profile(path: Path) -> "DomainProfile | None":
    """Load a single DomainProfile from a YAML file. Returns None on failure."""
    try:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not isinstance(data, dict):
            logger.warning("Profile YAML %s is not a dict", path)
            return None
        profile = DomainProfile.from_dict(data)
        logger.debug("Loaded profile '%s' from %s", profile.name, path)
        return profile
    except ImportError:
        return None
    except Exception as exc:
        logger.warning("Failed to load profile from %s: %s", path, exc)
        return None


def _load_profiles_from_dir(directory: Path) -> dict[str, DomainProfile]:
    """Scan a directory for *.yaml/*.yml profile files and return all valid profiles."""
    profiles: dict[str, DomainProfile] = {}
    if not directory.exists():
        return profiles
    for path in sorted(directory.glob("*.yaml")) + sorted(directory.glob("*.yml")):
        profile = _load_yaml_profile(path)
        if profile and profile.name:
            profiles[profile.name] = profile
    return profiles


class ProfileResolver:
    """
    Resolves domain profiles.

    Priority (highest to lowest):
      1. Runtime overrides (.override())
      2. Dynamically registered profiles (.register_profile())
      3. YAML files in jw_claw/profiles/
      4. Built-in hardcoded profiles
      5. "general" fallback
    """

    def __init__(self, profiles_dir: "Path | None" = None):
        self._profiles_dir = profiles_dir or _PROFILES_DIR
        self._profiles: dict[str, DomainProfile] = {
            k: deepcopy(v) for k, v in _BUILTIN_PROFILES.items()
        }
        # YAML files override built-ins
        self._profiles.update(_load_profiles_from_dir(self._profiles_dir))
        self._overrides: dict[str, dict] = {}
        self._load_from_env()
        logger.info(
            "ProfileResolver: loaded %d profiles (%s)",
            len(self._profiles),
            ", ".join(self._profiles),
        )

    def reload(self) -> None:
        """Re-scan the profiles directory and refresh YAML-sourced profiles."""
        self._profiles.update(_load_profiles_from_dir(self._profiles_dir))
        logger.info("ProfileResolver.reload: %d profiles", len(self._profiles))

    def _load_from_env(self) -> None:
        for domain in list(self._profiles):
            prefix = f"JW_CLAW_{domain.upper()}"
            val = os.getenv(f"{prefix}_MAX_STEPS")
            if val:
                try:
                    self._profiles[domain].max_steps = int(val)
                except (ValueError, TypeError):
                    pass

    def resolve(self, domain: str) -> DomainProfile:
        profile = self._profiles.get(domain) or self._profiles.get("general")
        resolved = deepcopy(profile)
        for key, value in self._overrides.get(domain, {}).items():
            if hasattr(resolved, key):
                setattr(resolved, key, value)
        return resolved

    def register_profile(self, profile: DomainProfile) -> None:
        self._profiles[profile.name] = deepcopy(profile)

    def override(self, domain: str, **kwargs: Any) -> None:
        self._overrides.setdefault(domain, {}).update(kwargs)

    def list_profiles(self) -> list[dict]:
        return [p.to_dict() for p in self._profiles.values()]

    def get_available_domains(self) -> list[str]:
        return list(self._profiles.keys())
