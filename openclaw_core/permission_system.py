
"""
权限系统 - 企业级安全控制

基于 Claude Code 的 Permission System 设计

4 种权限模式：
- DEFAULT: 每个潜在破坏性操作都提示用户
- PLAN: 显示完整执行计划，一次批量批准
- BYPASS: 自动批准所有操作（危险）
- AUTO: ML 分类器自动决定（实验性）
"""

from enum import Enum
import fnmatch


class PermissionMode(Enum):
    """
    权限模式
    """
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"


class PermissionRule:
    """
    权限规则

    示例:
        PermissionRule(pattern="Bash(git *)", allow=True)
        PermissionRule(pattern="FileEdit(/src/*)", allow=True)
    """
    def __init__(self, pattern, allow):
        self.pattern = pattern
        self.allow = allow


class PermissionManager:
    """
    权限管理器

    基于 Claude Code 的 PermissionManager 设计
    """

    def __init__(self):
        self.mode = PermissionMode.DEFAULT
        self.rules = []

    def add_rule(self, pattern, allow):
        """
        添加权限规则

        示例:
            manager.add_rule("FileRead(*)", allow=True)
            manager.add_rule("Bash(git *)", allow=True)
            manager.add_rule("Bash(rm -rf *)", allow=False)
        """
        self.rules.append(PermissionRule(pattern, allow))

    def set_mode(self, mode):
        """
        设置权限模式

        示例:
            manager.set_mode(PermissionMode.PLAN)
        """
        self.mode = mode

    def check_permission(self, tool_name, args, prompt_user=None):
        """
        检查权限

        Args:
            tool_name: 工具名称
            args: 工具参数
            prompt_user: 可选的用户提示回调函数

        Returns:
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

    def _auto_decide(self, tool_name, args):
        """
        ML 分类器自动决定（占位实现）

        在实际项目中，可以训练一个简单的分类器
        来自动判断某个操作是否安全
        """
        safe_tools = [
            "FileRead", "Glob", "Grep", "WebFetch", "ListMcpResources"
        ]

        if tool_name in safe_tools:
            return True

        dangerous_patterns = [
            "rm -rf",
            "mkfs",
            ":(){ :|:&amp; };:",
            "chmod 777",
        ]

        args_str = str(args).lower()
        for pattern in dangerous_patterns:
            if pattern in args_str:
                return False

        return False

    def get_rules(self):
        """
        获取所有权限规则
        """
        return self.rules.copy()

    def clear_rules(self):
        """
        清空所有权限规则
        """
        self.rules = []

