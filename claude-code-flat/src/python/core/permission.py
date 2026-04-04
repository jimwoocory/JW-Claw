
"""
权限系统 - 四种模式 + 规则系统
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional, Callable
import fnmatch


class PermissionMode(Enum):
    """权限模式"""
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"


@dataclass
class PermissionRule:
    """权限规则"""
    pattern: str
    allow: bool


class PermissionManager:
    """权限管理器"""

    def __init__(self):
        self.mode = PermissionMode.DEFAULT
        self.rules: List[PermissionRule] = []

    def add_rule(self, pattern: str, allow: bool):
        """
        添加权限规则

        示例:
            add_rule("Bash(git *)", allow=True)
            add_rule("FileEdit(/src/*)", allow=True)
        """
        self.rules.append(PermissionRule(pattern, allow))

    def check_permission(
        self,
        tool_name: str,
        args: Dict,
        prompt_user: Optional[Callable] = None
    ) -&gt; bool:
        """
        检查权限

        返回:
            bool: 是否允许执行
        """
        args_str = ", ".join([f"{k}={v}" for k, v in args.items()])
        invocation_str = f"{tool_name}({args_str})"

        for rule in self.rules:
            if fnmatch.fnmatch(invocation_str, rule.pattern):
                return rule.allow

        if self.mode == PermissionMode.BYPASS:
            return True
        elif self.mode == PermissionMode.DEFAULT:
            if prompt_user:
                return prompt_user(tool_name, args)
            return False
        elif self.mode == PermissionMode.PLAN:
            if prompt_user:
                return prompt_user(tool_name, args, plan_mode=True)
            return False
        elif self.mode == PermissionMode.AUTO:
            return self._auto_decide(tool_name, args)

        return False

    def _auto_decide(self, tool_name: str, args: Dict) -&gt; bool:
        """ML 分类器自动决定（占位实现）"""
        safe_tools = [
            "FileRead", "Glob", "Grep", "WebFetch", "ListMcpResources"
        ]
        if tool_name in safe_tools:
            return True
        return False

