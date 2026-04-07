from __future__ import annotations

from copy import deepcopy

MARKETING_RULES = {
    "output_style": {
        "use_emoji": True,
        "use_sections": True,
        "max_section_depth": 3,
        "language": "zh-CN",
    },
    "content_guidelines": {
        "brand_safe": True,
        "no_false_claims": True,
        "disclaimer_required": False,
        "source_citation": True,
    },
    "workflow_defaults": {
        "max_research_steps": 3,
        "max_analysis_steps": 2,
        "max_generation_steps": 2,
        "require_review": True,
    },
    "tool_preferences": {
        "search_engine": "opencli",
        "llm_provider": "default",
        "analysis_method": "template",
    },
}

COMMAND_TO_WORKFLOW = {
    "mtoc_hot": "hot_topic_marketing",
    "mtoc_competitor": "competitor_analysis",
    "mtoc_news": "news_marketing",
    "mtoc_data": "data_collection_analysis",
    "mt_marketing": "marketing_planner",
    "mt_copy": "creative_copywriting",
    "mt_event": "event_planner",
    "mt_pr": "pr_management",
    "mt_analytics": "data_analytics",
}


class MarketingRules:
    def __init__(self):
        self._rules = deepcopy(MARKETING_RULES)
        self._command_map = dict(COMMAND_TO_WORKFLOW)

    def get(self, key_path: str, default=None):
        keys = key_path.split(".")
        value = self._rules
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key_path: str, value):
        keys = key_path.split(".")
        target = self._rules
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value

    def resolve_workflow(self, command: str) -> str | None:
        return self._command_map.get(command)

    def register_command(self, command: str, workflow_name: str):
        self._command_map[command] = workflow_name

    def to_dict(self) -> dict:
        return {
            "rules": deepcopy(self._rules),
            "command_map": dict(self._command_map),
        }
