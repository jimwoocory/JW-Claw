
from astrbot.api.event import AstrMessageEvent, filter


class BaseCommands:
    def __init__(self, plugin):
        self.plugin = plugin

    @filter.command("oc_core")
    async def openclaw_core_help(self, event: AstrMessageEvent):
        help_text = """Openclaw Core v2 功能命令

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
        about_text = """Openclaw Core v2.0.0

基于 Claude Code 架构的企业级增强模块，包含：

功能标志系统 - 灵活开关所有功能
权限系统 - 4 种权限模式
任务系统 - 后台任务管理
记忆系统 - 项目记忆管理

模块化设计，分类管理！"""
        yield event.plain_result(about_text)

    @filter.command("oc_demo")
    async def run_demo(self, event: AstrMessageEvent):
        demo_text = """Openclaw Core v2 演示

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

