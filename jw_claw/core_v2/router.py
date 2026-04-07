from __future__ import annotations

from copy import deepcopy
import re
from dataclasses import dataclass, field
from enum import Enum

from .schemas.message import Message


class RouteAction(str, Enum):
    DOMAIN_WORKFLOW = "domain_workflow"
    DIRECT_COMMAND = "direct_command"
    TOOL_CALL = "tool_call"
    CHAT = "chat"
    FALLBACK = "fallback"
    BLOCK = "block"


@dataclass
class RouteRule:
    pattern: str = ""
    action: RouteAction = RouteAction.CHAT
    domain: str = ""
    tool: str = ""
    priority: int = 0
    metadata: dict = field(default_factory=dict)
    description: str = ""

    def matches(self, message: Message) -> bool:
        if not self.pattern:
            return True
        text = (message.content or "").lower()
        return bool(re.search(self.pattern.lower(), text))


@dataclass
class RouteResult:
    action: RouteAction = RouteAction.CHAT
    domain: str = "general"
    target: str = ""
    confidence: float = 1.0
    rule: RouteRule | None = None
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "action": self.action.value,
            "domain": self.domain,
            "target": self.target,
            "confidence": self.confidence,
            "metadata": deepcopy(self.metadata),
        }


class Router:
    DEFAULT_DOMAINS = ["general", "marketing", "support", "dev"]

    COMMAND_PREFIXES = {
        "mtoc_": ("marketing", RouteAction.DOMAIN_WORKFLOW),
        "mt_": ("marketing", RouteAction.DOMAIN_WORKFLOW),
        "oc_": ("general", RouteAction.DIRECT_COMMAND),
        "oc2_": ("general", RouteAction.DIRECT_COMMAND),
        "help": ("general", RouteAction.CHAT),
    }

    INTENT_KEYWORDS = [
        (RouteRule(pattern=r"营销|推广|广告|文案|品牌|campaign|marketing",
                  action=RouteAction.DOMAIN_WORKFLOW, domain="marketing",
                  priority=80, description="营销相关意图")),
        (RouteRule(pattern=r"竞品|分析|数据|报告|analytics|competitor",
                  action=RouteAction.DOMAIN_WORKFLOW, domain="marketing",
                  priority=75, description="数据分析意图")),
        (RouteRule(pattern=r"热点|话题|新闻|trend|hot.*topic",
                  action=RouteAction.DOMAIN_WORKFLOW, domain="marketing",
                  priority=78, description="热点追踪意图")),
        (RouteRule(pattern=r"创意|文案|copy|slogan|标题",
                  action=RouteAction.DOMAIN_WORKFLOW, domain="marketing",
                  priority=76, description="创意文案意图")),
        (RouteRule(pattern=r"活动|策划|event|方案|plan",
                  action=RouteAction.DOMAIN_WORKFLOW, domain="marketing",
                  priority=77, description="活动策划意图")),
    ]

    def __init__(self):
        self.rules: list[RouteRule] = list(self.INTENT_KEYWORDS)
        self._custom_rules: list[RouteRule] = []
        self._blocked_patterns: list[re.Pattern] = []

    def add_rule(self, rule: RouteRule):
        self._custom_rules.append(rule)
        self._custom_rules.sort(key=lambda r: r.priority, reverse=True)

    def add_block_pattern(self, pattern: str):
        self._blocked_patterns.append(re.compile(pattern, re.IGNORECASE))

    def route(self, message: Message) -> RouteResult:
        blocked = self._check_block(message)
        if blocked:
            return RouteResult(action=RouteAction.BLOCK, confidence=1.0, metadata={"reason": blocked})

        cmd_result = self._route_by_command(message)
        if cmd_result:
            return cmd_result

        intent_result = self._route_by_intent(message)
        if intent_result:
            return intent_result

        return RouteResult(
            action=RouteAction.CHAT,
            domain="general",
            confidence=0.3,
            metadata={"reason": "no_match_fallback"},
        )

    def _check_block(self, message: Message) -> str | None:
        text = message.content or ""
        for pattern in self._blocked_patterns:
            if pattern.search(text):
                return f"匹配屏蔽规则: {pattern.pattern}"
        return None

    def _route_by_command(self, message: Message) -> RouteResult | None:
        if not message.is_command():
            return None
        cmd, arg = message.extract_command()
        if not cmd:
            return None
        for prefix, (domain, action) in self.COMMAND_PREFIXES.items():
            if cmd.startswith(prefix):
                return RouteResult(
                    action=action,
                    domain=domain,
                    target=cmd,
                    confidence=0.95,
                    metadata={"command": cmd, "argument": arg},
                )
        return RouteResult(
            action=RouteAction.DIRECT_COMMAND,
            domain="general",
            target=cmd,
            confidence=0.9,
            metadata={"command": cmd, "argument": arg},
        )

    def _route_by_intent(self, message: Message | None) -> RouteResult | None:
        all_rules = self._custom_rules + self.rules
        all_rules.sort(key=lambda r: r.priority, reverse=True)
        for rule in all_rules:
            if rule.matches(message):
                return RouteResult(
                    action=rule.action,
                    domain=rule.domain or "general",
                    target=rule.tool,
                    confidence=min(0.9, rule.priority / 100.0),
                    rule=rule,
                    metadata=rule.metadata,
                )
        return None

    def list_rules(self) -> list[dict]:
        result = []
        for rule in self.INTENT_KEYWORDS + self._custom_rules:
            result.append({
                "pattern": rule.pattern,
                "action": rule.action.value,
                "domain": rule.domain,
                "priority": rule.priority,
                "description": rule.description,
            })
        return result
