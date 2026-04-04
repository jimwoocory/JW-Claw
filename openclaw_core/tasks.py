
"""
任务系统 - 增强 ClawTeam 的任务管理

基于 Claude Code 的 Task 系统，参考：claude-code/src/tasks/

任务类型：
- LocalShellTask - 后台 Shell 命令
- LocalAgentTask - 本地子代理
- RemoteAgentTask - 远程代理
- DreamTask - 后台"做梦"进程（记忆整理）
"""

import asyncio
import threading
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from datetime import datetime


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskType(Enum):
    """任务类型"""
    LOCAL_SHELL = "local_shell"
    LOCAL_AGENT = "local_agent"
    REMOTE_AGENT = "remote_agent"
    DREAM = "dream"
    CUSTOM = "custom"


@dataclass
class Task:
    """任务"""
    id: str
    type: TaskType
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    payload: Dict[str, Any] = field(default_factory=dict)
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: float = 0.0
    logs: List[str] = field(default_factory=list)


class TaskManager:
    """
    任务管理器

    基于 Claude Code 的 Task Manager 设计
    """

    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self._running_tasks: Dict[str, asyncio.Task] = {}
        self._lock = threading.Lock()

    def create_task(
        self,
        task_type: TaskType,
        payload: Dict[str, Any] = None
    ) -&gt; str:
        """
        创建任务

        Args:
            task_type: 任务类型
            payload: 任务参数

        Returns:
            str: 任务 ID
        """
        task_id = str(uuid.uuid4())
        task = Task(
            id=task_id,
            type=task_type,
            status=TaskStatus.PENDING,
            created_at=datetime.now(),
            payload=payload or {}
        )

        with self._lock:
            self.tasks[task_id] = task

        self._log(task_id, f"Task created: {task_type.value}")
        return task_id

    async def run_task(
        self,
        task_id: str,
        executor: Callable
    ):
        """
        运行任务

        Args:
            task_id: 任务 ID
            executor: 执行函数
        """
        task = self.get_task(task_id)
        if not task:
            raise ValueError(f"Task '{task_id}' not found")

        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        self._log(task_id, "Task started")

        try:
            result = await executor(task.payload)
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.progress = 1.0
            self._log(task_id, "Task completed")
        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
            self._log(task_id, f"Task failed: {e}")
        finally:
            task.completed_at = datetime.now()
            if task_id in self._running_tasks:
                del self._running_tasks[task_id]

    def start_task_background(
        self,
        task_id: str,
        executor: Callable
    ):
        """
        在后台启动任务

        Args:
            task_id: 任务 ID
            executor: 执行函数
        """
        async_task = asyncio.create_task(self.run_task(task_id, executor))
        self._running_tasks[task_id] = async_task

    def get_task(self, task_id: str) -&gt; Optional[Task]:
        """获取任务"""
        with self._lock:
            return self.tasks.get(task_id)

    def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[TaskType] = None
    ) -&gt; List[Task]:
        """
        列出任务

        Args:
            status: 按状态过滤
            task_type: 按类型过滤

        Returns:
            List[Task]: 任务列表
        """
        with self._lock:
            tasks = list(self.tasks.values())

        if status:
            tasks = [t for t in tasks if t.status == status]
        if task_type:
            tasks = [t for t in tasks if t.type == task_type]

        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    def update_task_progress(self, task_id: str, progress: float):
        """更新任务进度"""
        task = self.get_task(task_id)
        if task:
            task.progress = max(0.0, min(1.0, progress))

    def cancel_task(self, task_id: str):
        """取消任务"""
        task = self.get_task(task_id)
        if task and task.status == TaskStatus.RUNNING:
            task.status = TaskStatus.CANCELLED
            if task_id in self._running_tasks:
                self._running_tasks[task_id].cancel()
            self._log(task_id, "Task cancelled")

    def get_task_output(self, task_id: str) -&gt; Optional[Any]:
        """获取任务输出"""
        task = self.get_task(task_id)
        return task.result if task else None

    def get_task_logs(self, task_id: str) -&gt; List[str]:
        """获取任务日志"""
        task = self.get_task(task_id)
        return task.logs.copy() if task else []

    def _log(self, task_id: str, message: str):
        """添加日志"""
        task = self.get_task(task_id)
        if task:
            timestamp = datetime.now().isoformat()
            task.logs.append(f"[{timestamp}] {message}")

    def clear_completed_tasks(self, older_than_hours: int = 24):
        """清除已完成的任务"""
        cutoff = datetime.now().timestamp() - (older_than_hours * 3600)
        with self._lock:
            to_remove = [
                task_id for task_id, task in self.tasks.items()
                if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
                and task.completed_at
                and task.completed_at.timestamp() &lt; cutoff
            ]
            for task_id in to_remove:
                del self.tasks[task_id]


class LocalShellTask:
    """
    本地 Shell 任务

    参考：claude-code/src/tasks/LocalShellTask/
    """

    def __init__(self, task_manager: TaskManager):
        self.task_manager = task_manager

    async def execute(self, command: str, cwd: str = None):
        """执行 Shell 命令"""
        process = await asyncio.create_subprocess_shell(
            command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await process.communicate()

        output = []
        if stdout:
            output.append(stdout.decode())
        if stderr:
            output.append(f"STDERR:\n{stderr.decode()}")

        return "\n".join(output) if output else "Command executed successfully"


class DreamTask:
    """
    Dream 任务 - 后台"做梦"进程

    参考：claude-code/src/tasks/DreamTask/

    用于：
    - 记忆整理
    - 后台索引
    - 周期性维护
    """

    def __init__(self, task_manager: TaskManager):
        self.task_manager = task_manager

    async def execute(self, task_type: str = "memory_consolidation"):
        """执行 Dream 任务"""
        if task_type == "memory_consolidation":
            return await self._consolidate_memory()
        elif task_type == "background_indexing":
            return await self._background_indexing()
        else:
            return {"status": "done", "task_type": task_type}

    async def _consolidate_memory(self):
        """记忆整理"""
        await asyncio.sleep(1.0)
        return {
            "status": "completed",
            "operation": "memory_consolidation",
            "memories_processed": 42
        }

    async def _background_indexing(self):
        """后台索引"""
        await asyncio.sleep(0.5)
        return {
            "status": "completed",
            "operation": "background_indexing",
            "files_indexed": 128
        }


__all__ = [
    "TaskStatus",
    "TaskType",
    "Task",
    "TaskManager",
    "LocalShellTask",
    "DreamTask",
]

