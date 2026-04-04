
from astrbot.api.event import AstrMessageEvent, filter
from ..core import TaskType


class TaskCommands:
    def __init__(self, plugin):
        self.plugin = plugin

    @filter.command("oc_tasks")
    async def list_tasks(self, event: AstrMessageEvent):
        try:
            tasks = self.plugin.task_manager.list_tasks()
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
            task_id = self.plugin.task_manager.create_task(
                TaskType.LOCAL_SHELL,
                {"command": command}
            )
            yield event.plain_result(f"✅ 已创建任务: {task_id}")
        except Exception as e:
            yield event.plain_result(f"创建任务失败: {e}")

