
import os
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, filter


FEATURE_FLAGS = {
    "RAGFLOW": os.getenv("OPENCLAW_RAGFLOW", "true").lower() == "true",
    "ASTRBOT": os.getenv("OPENCLAW_ASTRBOT", "true").lower() == "true",
    "CLAWTEAM": os.getenv("OPENCLAW_CLAWTEAM", "true").lower() == "true",
    "STAR_OFFICE_UI": os.getenv("OPENCLAW_STAR_OFFICE_UI", "true").lower() == "true",
    "LOSSLESS_CONTEXT": os.getenv("OPENCLAW_LOSSLESS_CONTEXT", "true").lower() == "true",
}


def is_feature_enabled(flag_name):
    return FEATURE_FLAGS.get(flag_name, False)


def enable_feature(flag_name):
    if flag_name in FEATURE_FLAGS:
        FEATURE_FLAGS[flag_name] = True


def disable_feature(flag_name):
    if flag_name in FEATURE_FLAGS:
        FEATURE_FLAGS[flag_name] = False


def get_feature_status():
    return FEATURE_FLAGS.copy()


class PermissionMode(Enum):
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"


@dataclass
class PermissionRule:
    pattern: str
    allow: bool


class PermissionManager:
    def __init__(self):
        self.rules = []
        self.mode = PermissionMode.DEFAULT
        self._add_default_rules()

    def _add_default_rules(self):
        self.add_rule("FileRead(*)", allow=True)
        self.add_rule("Bash(git *)", allow=True)
        self.add_rule("ClawTeam(*)", allow=True)

    def add_rule(self, pattern, allow):
        self.rules.append(PermissionRule(pattern=pattern, allow=allow))

    def set_mode(self, mode):
        self.mode = mode

    def get_rules(self):
        return self.rules.copy()


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskType(Enum):
    LOCAL_SHELL = "local_shell"
    DREAM = "dream"


@dataclass
class Task:
    id: str
    type: TaskType
    status: TaskStatus
    created_at: datetime
    started_at: datetime = None
    completed_at: datetime = None
    payload: dict = field(default_factory=dict)
    result: object = None
    error: str = None
    progress: float = 0.0
    logs: list = field(default_factory=list)


class TaskManager:
    def __init__(self):
        self.tasks = {}

    def create_task(self, task_type, payload=None):
        import uuid
        task_id = str(uuid.uuid4())
        task = Task(
            id=task_id,
            type=task_type,
            status=TaskStatus.PENDING,
            created_at=datetime.now(),
            payload=payload or {}
        )
        self.tasks[task_id] = task
        return task_id

    def list_tasks(self, status=None, task_type=None):
        tasks = list(self.tasks.values())
        if status:
            tasks = [t for t in tasks if t.status == status]
        if task_type:
            tasks = [t for t in tasks if t.type == task_type]
        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    def get_task(self, task_id):
        return self.tasks.get(task_id)


@dataclass
class Memory:
    id: str
    content: str
    source: str
    created_at: datetime
    importance: float = 0.5
    tags: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class MemoryManager:
    def __init__(self):
        self.memories = {}

    def add_memory(self, content, source="manual", importance=0.5, tags=None):
        import uuid
        memory_id = str(uuid.uuid4())
        memory = Memory(
            id=memory_id,
            content=content,
            source=source,
            created_at=datetime.now(),
            importance=importance,
            tags=tags or []
        )
        self.memories[memory_id] = memory
        return memory_id

    def list_memories(self, source=None, limit=100):
        memories = list(self.memories.values())
        if source:
            memories = [m for m in memories if m.source == source]
        memories.sort(key=lambda m: m.created_at, reverse=True)
        return memories[:limit]

    def search_memories(self, query, limit=10, min_importance=0.0):
        results = []
        query_lower = query.lower()
        for memory in self.memories.values():
            if memory.importance &lt; min_importance:
                continue
            if query_lower in memory.content.lower():
                results.append(memory)
        results.sort(key=lambda m: m.importance, reverse=True)
        return results[:limit]

    def compress_memories(self, max_age_days=30):
        import time
        cutoff = time.time() - (max_age_days * 86400)
        to_compress = []
        for memory_id, memory in list(self.memories.items()):
            if memory.created_at.timestamp() &lt; cutoff:
                to_compress.append(memory_id)
        for memory_id in to_compress:
            memory = self.memories[memory_id]
            memory.importance *= 0.5
        return len(to_compress)


@star.register("openclaw_core", "OpenClaw Team", "Openclaw Core 功能插件", "1.0.0")
class OpenClawCorePlugin(star.Star):
    def __init__(self, context):
        super().__init__(context)
        self.permission_manager = PermissionManager()
        self.task_manager = TaskManager()
        self.memory_manager = MemoryManager()
        print("[openclaw_core] 插件加载成功!")

    @filter.command("oc_core")
    async def openclaw_core_help(self, event: AstrMessageEvent):
        help_text = """Openclaw Core 功能命令

功能标志系统
/oc_flags - 查看所有功能标志状态
/oc_flags_enable &lt;flag&gt; - 启用功能
/oc_flags_disable &lt;flag&gt; - 禁用功能

权限系统
/oc_perms - 查看当前权限规则
/oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt; - 添加权限规则
/oc_perms_mode &lt;mode&gt; - 设置权限模式

任务系统
/oc_tasks - 列出所有任务
/oc_task_create &lt;command&gt; - 创建 Shell 任务

记忆系统
/oc_memory - 列出记忆
/oc_memory_add &lt;content&gt; - 添加记忆
/oc_memory_search &lt;query&gt; - 搜索记忆

更多详情: /oc_core_about"""
        yield event.plain_result(help_text)

    @filter.command("oc_core_about")
    async def openclaw_core_about(self, event: AstrMessageEvent):
        about_text = """Openclaw Core v1.0.0

基于 Claude Code 架构的企业级增强模块，包含：

功能标志系统 - 灵活开关所有功能
权限系统 - 4 种权限模式
任务系统 - 后台任务管理
记忆系统 - 项目记忆管理

集成在 AstrBot 中使用！"""
        yield event.plain_result(about_text)

    @filter.command("oc_flags")
    async def show_feature_flags(self, event: AstrMessageEvent):
        try:
            status = get_feature_status()
            lines = ["功能标志状态", ""]
            for flag, enabled in status.items():
                icon = "✅" if enabled else "❌"
                lines.append(f"{icon} {flag}: {'启用' if enabled else '禁用'}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取功能标志失败: {e}")

    @filter.command("oc_flags_enable")
    async def enable_feature_flag(self, event: AstrMessageEvent):
        flag_name = event.message_str.strip()
        if not flag_name:
            yield event.plain_result("请指定要启用的功能标志，例如: /oc_flags_enable RAGFLOW")
            return
        try:
            enable_feature(flag_name)
            yield event.plain_result(f"✅ 已启用功能: {flag_name}")
        except Exception as e:
            yield event.plain_result(f"启用失败: {e}")

    @filter.command("oc_flags_disable")
    async def disable_feature_flag(self, event: AstrMessageEvent):
        flag_name = event.message_str.strip()
        if not flag_name:
            yield event.plain_result("请指定要禁用的功能标志，例如: /oc_flags_disable RAGFLOW")
            return
        try:
            disable_feature(flag_name)
            yield event.plain_result(f"✅ 已禁用功能: {flag_name}")
        except Exception as e:
            yield event.plain_result(f"禁用失败: {e}")

    @filter.command("oc_perms")
    async def show_permissions(self, event: AstrMessageEvent):
        try:
            rules = self.permission_manager.get_rules()
            mode = self.permission_manager.mode
            lines = [f"权限规则 (模式: {mode.value})", ""]
            if not rules:
                lines.append("暂无权限规则")
            else:
                for i, rule in enumerate(rules, 1):
                    icon = "✅" if rule.allow else "❌"
                    lines.append(f"{i}. {icon} {rule.pattern}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取权限规则失败: {e}")

    @filter.command("oc_perms_add")
    async def add_permission_rule(self, event: AstrMessageEvent):
        parts = event.message_str.strip().rsplit(maxsplit=1)
        if len(parts) != 2:
            yield event.plain_result("使用格式: /oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt;")
            return
        pattern, action = parts
        allow = action.lower() in ["allow", "true", "1", "yes"]
        try:
            self.permission_manager.add_rule(pattern, allow)
            icon = "✅" if allow else "❌"
            yield event.plain_result(f"{icon} 已添加权限规则: {pattern}")
        except Exception as e:
            yield event.plain_result(f"添加权限规则失败: {e}")

    @filter.command("oc_perms_mode")
    async def set_permission_mode(self, event: AstrMessageEvent):
        mode_str = event.message_str.strip().lower()
        mode_map = {
            "default": PermissionMode.DEFAULT,
            "plan": PermissionMode.PLAN,
            "bypass": PermissionMode.BYPASS,
            "auto": PermissionMode.AUTO,
        }
        if mode_str not in mode_map:
            yield event.plain_result("可用模式: default, plan, bypass, auto")
            return
        try:
            self.permission_manager.set_mode(mode_map[mode_str])
            yield event.plain_result(f"✅ 已设置权限模式: {mode_str}")
        except Exception as e:
            yield event.plain_result(f"设置权限模式失败: {e}")

    @filter.command("oc_tasks")
    async def list_tasks(self, event: AstrMessageEvent):
        try:
            tasks = self.task_manager.list_tasks()
            lines = ["任务列表", ""]
            if not tasks:
                lines.append("暂无任务")
            else:
                for task in tasks:
                    status_icon = {
                        "pending": "⏳",
                        "running": "🔄",
                        "completed": "✅",
                        "failed": "❌",
                        "cancelled": "🚫",
                    }.get(task.status.value, "❓")
                    lines.append(f"{status_icon} {task.id}: {task.type.value}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取任务列表失败: {e}")

    @filter.command("oc_task_create")
    async def create_task(self, event: AstrMessageEvent):
        command = event.message_str.strip()
        if not command:
            yield event.plain_result("请指定要执行的命令，例如: /oc_task_create ls -la")
            return
        try:
            task_id = self.task_manager.create_task(
                TaskType.LOCAL_SHELL,
                {"command": command}
            )
            yield event.plain_result(f"✅ 已创建任务: {task_id}")
        except Exception as e:
            yield event.plain_result(f"创建任务失败: {e}")

    @filter.command("oc_memory")
    async def list_memories(self, event: AstrMessageEvent):
        try:
            memories = self.memory_manager.list_memories(limit=20)
            lines = ["记忆列表", ""]
            if not memories:
                lines.append("暂无记忆")
            else:
                for i, memory in enumerate(memories, 1):
                    importance = "⭐" * int(memory.importance * 5)
                    lines.append(f"{i}. [{importance}] {memory.content[:50]}...")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取记忆列表失败: {e}")

    @filter.command("oc_memory_add")
    async def add_memory(self, event: AstrMessageEvent):
        content = event.message_str.strip()
        if not content:
            yield event.plain_result("请输入记忆内容，例如: /oc_memory_add 这是一条重要的记忆")
            return
        try:
            memory_id = self.memory_manager.add_memory(
                content=content,
                source="astrbot",
                importance=0.7
            )
            yield event.plain_result(f"✅ 已添加记忆 (ID: {memory_id})")
        except Exception as e:
            yield event.plain_result(f"添加记忆失败: {e}")

    @filter.command("oc_memory_search")
    async def search_memory(self, event: AstrMessageEvent):
        query = event.message_str.strip()
        if not query:
            yield event.plain_result("请输入搜索关键词，例如: /oc_memory_search 重要")
            return
        try:
            results = self.memory_manager.search_memories(query, limit=5)
            lines = [f"🔍 记忆搜索: {query}", ""]
            if not results:
                lines.append("未找到匹配的记忆")
            else:
                for i, memory in enumerate(results, 1):
                    importance = "⭐" * int(memory.importance * 5)
                    lines.append(f"{i}. [{importance}] {memory.content}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"搜索记忆失败: {e}")

    @filter.command("oc_demo")
    async def run_demo(self, event: AstrMessageEvent):
        demo_text = """Openclaw Core 演示

功能标志系统已就绪
- /oc_flags - 查看所有功能
- /oc_flags_enable RAGFLOW - 启用 RAGFlow

权限系统已就绪
- /oc_perms - 查看权限规则
- 已有默认规则: FileRead(*), Bash(git *), ClawTeam(*)

任务系统已就绪
- /oc_tasks - 列出任务
- /oc_task_create ls -la - 创建任务

记忆系统已就绪
- /oc_memory - 列出记忆
- /oc_memory_add "这是测试记忆" - 添加记忆
- /oc_memory_search "测试" - 搜索记忆

更多命令: /oc_core"""
        yield event.plain_result(demo_text)

