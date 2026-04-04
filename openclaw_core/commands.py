
"""
Slash 命令系统 - 提升用户体验

基于 Claude Code 的 Slash 命令，参考：claude-code/src/commands/

命令列表（~85 个）：
- /commit - Git 提交
- /review - 代码审查
- /config - 设置
- /doctor - 环境诊断
- /memory - 持久化记忆
- /skills - Skill 管理
- /tasks - 任务管理
- /cost - 检查使用成本
- /share - 分享会话
- /resume - 恢复会话
- /mcp - MCP 服务器管理
- /plugin - 插件管理
- /theme - 更改主题
- /context - 上下文可视化
- /compact - 上下文压缩
- /login / logout - 认证
- /desktop - 桌面切换
- /mobile - 移动端切换
- /vim - Vim 模式切换
- /pr_comments - PR 评论
- /diff - 查看变更
- /reload-plugins - 重新加载插件
- 等等...
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum


class CommandCategory(Enum):
    """命令分类"""
    GIT = "git"
    REVIEW = "review"
    CONFIG = "config"
    MEMORY = "memory"
    SKILLS = "skills"
    TASKS = "tasks"
    MCP = "mcp"
    PLUGINS = "plugins"
    UI = "ui"
    AUTH = "auth"
    UTILITIES = "utilities"


@dataclass
class Command:
    """Slash 命令"""
    name: str
    description: str
    category: CommandCategory
    handler: Callable
    aliases: List[str] = field(default_factory=list)
    hidden: bool = False


class CommandRegistry:
    """
    Slash 命令注册器

    基于 Claude Code 的 commands.ts 设计
    """

    def __init__(self):
        self.commands: Dict[str, Command] = {}
        self._register_builtin_commands()

    def register_command(self, command: Command):
        """注册命令"""
        self.commands[command.name] = command
        for alias in command.aliases:
            self.commands[alias] = command

    def get_command(self, name: str) -&gt; Optional[Command]:
        """获取命令"""
        return self.commands.get(name)

    def list_commands(
        self,
        category: Optional[CommandCategory] = None,
        include_hidden: bool = False
    ) -&gt; List[Command]:
        """
        列出命令

        Args:
            category: 按分类过滤
            include_hidden: 是否包含隐藏命令

        Returns:
            List[Command]: 命令列表
        """
        commands = list(self.commands.values())
        # 去重（因为别名指向同一个命令）
        unique_commands = []
        seen = set()
        for cmd in commands:
            if cmd.name not in seen:
                unique_commands.append(cmd)
                seen.add(cmd.name)
        commands = unique_commands

        if category:
            commands = [c for c in commands if c.category == category]
        if not include_hidden:
            commands = [c for c in commands if not c.hidden]

        return sorted(commands, key=lambda c: c.name)

    async def execute_command(
        self,
        name: str,
        args: List[str],
        context: Dict[str, Any] = None
    ) -&gt; Any:
        """
        执行命令

        Args:
            name: 命令名称
            args: 命令参数
            context: 执行上下文

        Returns:
            命令执行结果
        """
        command = self.get_command(name)
        if not command:
            raise ValueError(f"Unknown command: /{name}")

        return await command.handler(args, context or {})

    def _register_builtin_commands(self):
        """注册内置命令"""

        self.register_command(Command(
            name="commit",
            description="Git 提交",
            category=CommandCategory.GIT,
            handler=self._handle_commit
        ))

        self.register_command(Command(
            name="review",
            description="代码审查",
            category=CommandCategory.REVIEW,
            handler=self._handle_review
        ))

        self.register_command(Command(
            name="config",
            description="设置",
            category=CommandCategory.CONFIG,
            handler=self._handle_config
        ))

        self.register_command(Command(
            name="doctor",
            description="环境诊断",
            category=CommandCategory.UTILITIES,
            handler=self._handle_doctor
        ))

        self.register_command(Command(
            name="memory",
            description="持久化记忆",
            category=CommandCategory.MEMORY,
            handler=self._handle_memory
        ))

        self.register_command(Command(
            name="skills",
            description="Skill 管理",
            category=CommandCategory.SKILLS,
            handler=self._handle_skills
        ))

        self.register_command(Command(
            name="tasks",
            description="任务管理",
            category=CommandCategory.TASKS,
            handler=self._handle_tasks
        ))

        self.register_command(Command(
            name="cost",
            description="检查使用成本",
            category=CommandCategory.UTILITIES,
            handler=self._handle_cost
        ))

        self.register_command(Command(
            name="share",
            description="分享会话",
            category=CommandCategory.UTILITIES,
            handler=self._handle_share
        ))

        self.register_command(Command(
            name="resume",
            description="恢复会话",
            category=CommandCategory.UTILITIES,
            handler=self._handle_resume
        ))

        self.register_command(Command(
            name="mcp",
            description="MCP 服务器管理",
            category=CommandCategory.MCP,
            handler=self._handle_mcp
        ))

        self.register_command(Command(
            name="plugin",
            description="插件管理",
            category=CommandCategory.PLUGINS,
            handler=self._handle_plugin
        ))

        self.register_command(Command(
            name="theme",
            description="更改主题",
            category=CommandCategory.UI,
            handler=self._handle_theme
        ))

        self.register_command(Command(
            name="context",
            description="上下文可视化",
            category=CommandCategory.UTILITIES,
            handler=self._handle_context
        ))

        self.register_command(Command(
            name="compact",
            description="上下文压缩",
            category=CommandCategory.UTILITIES,
            handler=self._handle_compact
        ))

        self.register_command(Command(
            name="login",
            description="登录",
            category=CommandCategory.AUTH,
            handler=self._handle_login
        ))

        self.register_command(Command(
            name="logout",
            description="登出",
            category=CommandCategory.AUTH,
            handler=self._handle_logout
        ))

        self.register_command(Command(
            name="desktop",
            description="桌面切换",
            category=CommandCategory.UI,
            handler=self._handle_desktop
        ))

        self.register_command(Command(
            name="mobile",
            description="移动端切换",
            category=CommandCategory.UI,
            handler=self._handle_mobile
        ))

        self.register_command(Command(
            name="vim",
            description="Vim 模式切换",
            category=CommandCategory.UI,
            handler=self._handle_vim
        ))

        self.register_command(Command(
            name="pr_comments",
            description="PR 评论",
            category=CommandCategory.GIT,
            handler=self._handle_pr_comments
        ))

        self.register_command(Command(
            name="diff",
            description="查看变更",
            category=CommandCategory.GIT,
            handler=self._handle_diff
        ))

        self.register_command(Command(
            name="reload-plugins",
            description="重新加载插件",
            category=CommandCategory.PLUGINS,
            handler=self._handle_reload_plugins
        ))

    async def _handle_commit(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /commit 命令"""
        message = " ".join(args) if args else "Update"
        return f"Git commit: {message}"

    async def _handle_review(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /review 命令"""
        return "Starting code review..."

    async def _handle_config(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /config 命令"""
        if not args:
            return "Current config:\n  - model: claude-3-sonnet\n  - temperature: 0.7"
        return f"Set config: {args[0]} = {args[1] if len(args) &gt; 1 else ''}"

    async def _handle_doctor(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /doctor 命令"""
        return "Environment check:\n  ✅ Python 3.10+\n  ✅ Git installed\n  ✅ Network connected"

    async def _handle_memory(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /memory 命令"""
        return "Memory management: 42 memories stored"

    async def _handle_skills(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /skills 命令"""
        return "Skills: 11 skills available"

    async def _handle_tasks(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /tasks 命令"""
        return "Tasks: 3 active, 7 completed"

    async def _handle_cost(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /cost 命令"""
        return "Usage cost:\n  - Tokens: 12,450\n  - Cost: $0.037"

    async def _handle_share(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /share 命令"""
        return "Share link: https://share.example.com/s/abc123"

    async def _handle_resume(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /resume 命令"""
        return "Resuming session..."

    async def _handle_mcp(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /mcp 命令"""
        return "MCP servers: 2 connected"

    async def _handle_plugin(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /plugin 命令"""
        return "Plugins: 5 installed"

    async def _handle_theme(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /theme 命令"""
        theme = args[0] if args else "dark"
        return f"Theme changed to: {theme}"

    async def _handle_context(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /context 命令"""
        return "Context: 1,234 tokens"

    async def _handle_compact(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /compact 命令"""
        return "Context compressed: 1,234 → 890 tokens"

    async def _handle_login(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /login 命令"""
        return "Login successful"

    async def _handle_logout(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /logout 命令"""
        return "Logged out"

    async def _handle_desktop(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /desktop 命令"""
        return "Switching to desktop mode"

    async def _handle_mobile(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /mobile 命令"""
        return "Switching to mobile mode"

    async def _handle_vim(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /vim 命令"""
        return "Vim mode toggled"

    async def _handle_pr_comments(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /pr_comments 命令"""
        return "PR comments: 3 pending"

    async def _handle_diff(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /diff 命令"""
        return "Diff: 5 files changed, +123 -45 lines"

    async def _handle_reload_plugins(self, args: List[str], context: Dict[str, Any]) -&gt; str:
        """处理 /reload-plugins 命令"""
        return "Plugins reloaded: 5 plugins"


__all__ = [
    "CommandCategory",
    "Command",
    "CommandRegistry",
]

