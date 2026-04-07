"""
PromptLoader — loads prompt templates from YAML files in jw_claw/prompts/.

Directory layout:
  prompts/
    system/       system prompts (keyed by domain or tool name)
    planner/      combined/template prompts used by Executor
    formatter/    output formatting prompts (future use)

Each YAML file must have at minimum a `name` and `prompt` field.
PyYAML is used when available; otherwise a lightweight built-in parser
handles the simple scalar/block-literal format used by these files.

Usage:
    loader = get_prompt_loader()
    tpl = loader.get_planner("hot_topic_marketing")   # str or None
    sys = loader.get_system("marketing")               # str or None
"""
from __future__ import annotations

import logging
import re
import textwrap
from pathlib import Path
from typing import Optional

logger = logging.getLogger("jw_claw.prompt_loader")

_PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"

# Module-level singleton
_loader: Optional["PromptLoader"] = None


def get_prompt_loader() -> "PromptLoader":
    global _loader
    if _loader is None:
        _loader = PromptLoader()
    return _loader


# ── Lightweight YAML parser (no external deps) ───────────────────────────────

def _parse_simple_yaml(text: str) -> dict:
    """
    Parse the restricted YAML subset used by our prompt files:
      - top-level scalar keys:  key: value
      - block literal strings:  key: |\\n  indented content...
    Does NOT support: lists, nested dicts, anchors, etc.
    Falls back silently on parse error.
    """
    result: dict[str, str] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        # Skip comments and blank lines
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        # Match "key: |"  (block literal) or "key: value"
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)', line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val == "|":
            # Block literal: collect all indented lines that follow
            i += 1
            block_lines = []
            # Determine indent from first non-empty line
            indent = None
            while i < len(lines):
                bl = lines[i]
                if bl.strip() == "" and indent is None:
                    i += 1
                    continue
                stripped = bl.lstrip()
                if indent is None:
                    indent = len(bl) - len(stripped)
                # Stop if dedented back to top level
                if bl.strip() and (len(bl) - len(bl.lstrip())) < (indent or 0):
                    break
                block_lines.append(bl[indent:] if indent and len(bl) >= indent else bl)
                i += 1
            result[key] = "\n".join(block_lines).strip()
        else:
            # Strip surrounding quotes if present
            if (val.startswith('"') and val.endswith('"')) or \
               (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            result[key] = val
            i += 1
    return result


class PromptLoader:
    """
    Loads and caches prompt templates from YAML files.
    Uses PyYAML when available, falls back to built-in parser.
    """

    def __init__(self, prompts_dir: Optional[Path] = None):
        self._root = prompts_dir or _PROMPTS_DIR
        self._system: dict[str, str] = {}
        self._planner: dict[str, str] = {}
        self._formatter: dict[str, str] = {}
        self._load_all()

    # ── public API ──────────────────────────────────────────────────────────

    def get_system(self, name: str) -> Optional[str]:
        return self._system.get(name)

    def get_planner(self, name: str) -> Optional[str]:
        return self._planner.get(name)

    def get_formatter(self, name: str) -> Optional[str]:
        return self._formatter.get(name)

    def reload(self) -> None:
        self._system.clear()
        self._planner.clear()
        self._formatter.clear()
        self._load_all()
        logger.info(
            "PromptLoader reloaded: system=%d planner=%d",
            len(self._system), len(self._planner),
        )

    # ── internals ───────────────────────────────────────────────────────────

    def _load_all(self) -> None:
        self._system = self._load_dir(self._root / "system")
        self._planner = self._load_dir(self._root / "planner")
        self._formatter = self._load_dir(self._root / "formatter")
        logger.debug(
            "PromptLoader: system=%d planner=%d formatter=%d",
            len(self._system), len(self._planner), len(self._formatter),
        )

    def _load_dir(self, directory: Path) -> dict[str, str]:
        prompts: dict[str, str] = {}
        if not directory.exists():
            return prompts
        for path in sorted(directory.glob("*.yaml")) + sorted(directory.glob("*.yml")):
            name, prompt = self._load_file(path)
            if name and prompt:
                prompts[name] = prompt
        return prompts

    @staticmethod
    def _load_file(path: Path) -> tuple[str, str]:
        """Returns (name, prompt_text) or ("", "") on failure."""
        try:
            raw = path.read_text(encoding="utf-8")
        except Exception as exc:
            logger.warning("Cannot read %s: %s", path, exc)
            return "", ""

        # Try PyYAML first
        try:
            import yaml
            data = yaml.safe_load(raw)
            if isinstance(data, dict):
                name = data.get("name", path.stem)
                prompt = data.get("prompt", "")
                if isinstance(prompt, str) and prompt.strip():
                    return str(name), prompt.strip()
                return "", ""
        except ImportError:
            pass  # PyYAML not installed — use built-in parser
        except Exception as exc:
            logger.warning("PyYAML failed for %s: %s — trying built-in parser", path, exc)

        # Built-in parser fallback
        try:
            data = _parse_simple_yaml(raw)
            name = data.get("name", path.stem)
            prompt = data.get("prompt", "")
            if prompt.strip():
                return str(name), prompt.strip()
        except Exception as exc:
            logger.warning("Built-in YAML parser failed for %s: %s", path, exc)

        return "", ""
