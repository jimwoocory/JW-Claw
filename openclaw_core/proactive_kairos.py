
"""
Proactive 模式 &amp; Kairos - 主动模式、后台守护进程、持久会话

基于 Claude Code 的 Proactive 模式和 Kairos 系统，参考：claude-code/src/server/、claude-code/src/remote/

功能：
- Proactive 模式（主动等待）
- Kairos 后台守护进程
- 持久会话
- 后台任务处理
- 记忆整理（DreamTask）
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import asyncio
import threading
import uuid
from datetime import datetime, timedelta


class ProactiveState(Enum):
    """Proactive 状态"""
    IDLE = "idle"
    WAITING = "waiting"
    ACTIVE = "active"
    SLEEPING = "sleeping"


class KairosMode(Enum):
    """Kairos 模式"""
    STANDBY = "standby"
    MONITORING = "monitoring"
    DREAMING = "dreaming"
    PROCESSING = "processing"


@dataclass
class PersistentSession:
    """持久会话"""
    id: str
    created_at: datetime
    last_active: datetime
    state: Dict[str, Any] = field(default_factory=dict)
    is_paused: bool = False


@dataclass
class BackgroundTask:
    """后台任务"""
    id: str
    name: str
    task_type: str
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Any] = None
    error: Optional[str] = None


class ProactiveMode:
    """Proactive 模式"""

    def __init__(self):
        self._state: ProactiveState = ProactiveState.IDLE
        self._wait_duration: float = 0.0
        self._callbacks: List[Callable] = []
        self._enabled: bool = False

    async def enable(self):
        """启用 Proactive 模式"""
        self._enabled = True
        self._state = ProactiveState.IDLE
        print("Proactive mode enabled")

    async def disable(self):
        """禁用 Proactive 模式"""
        self._enabled = False
        self._state = ProactiveState.IDLE
        print("Proactive mode disabled")

    def is_enabled(self) -&gt; bool:
        """是否启用"""
        return self._enabled

    async def wait(self, duration_seconds: float):
        """
        主动等待

        Args:
            duration_seconds: 等待时长（秒）
        """
        if not self._enabled:
            return

        self._state = ProactiveState.WAITING
        self._wait_duration = duration_seconds
        self._notify_callbacks("wait_started", duration_seconds)

        await asyncio.sleep(duration_seconds)

        self._state = ProactiveState.IDLE
        self._notify_callbacks("wait_completed")

    def add_callback(self, callback: Callable):
        """添加回调"""
        self._callbacks.append(callback)

    def remove_callback(self, callback: Callable):
        """移除回调"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def _notify_callbacks(self, event: str, data: Any = None):
        """通知回调"""
        for callback in self._callbacks:
            try:
                callback(event, data)
            except Exception:
                pass


class KairosDaemon:
    """Kairos 后台守护进程"""

    def __init__(self):
        self._mode: KairosMode = KairosMode.STANDBY
        self._sessions: Dict[str, PersistentSession] = {}
        self._tasks: Dict[str, BackgroundTask] = {}
        self._running: bool = False
        self._task_queue: asyncio.Queue = asyncio.Queue()
        self._worker_task: Optional[asyncio.Task] = None

    async def start(self):
        """启动 Kairos 守护进程"""
        self._running = True
        self._mode = KairosMode.MONITORING
        self._worker_task = asyncio.create_task(self._worker_loop())
        print("Kairos daemon started")

    async def stop(self):
        """停止 Kairos 守护进程"""
        self._running = False
        self._mode = KairosMode.STANDBY
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
        print("Kairos daemon stopped")

    def create_session(self) -&gt; str:
        """
        创建持久会话

        Returns:
            str: 会话 ID
        """
        session_id = str(uuid.uuid4())
        session = PersistentSession(
            id=session_id,
            created_at=datetime.now(),
            last_active=datetime.now()
        )
        self._sessions[session_id] = session
        return session_id

    def get_session(self, session_id: str) -&gt; Optional[PersistentSession]:
        """获取会话"""
        return self._sessions.get(session_id)

    def update_session(self, session_id: str, state: Dict[str, Any]):
        """更新会话状态"""
        session = self.get_session(session_id)
        if session:
            session.state.update(state)
            session.last_active = datetime.now()

    def pause_session(self, session_id: str):
        """暂停会话"""
        session = self.get_session(session_id)
        if session:
            session.is_paused = True

    def resume_session(self, session_id: str):
        """恢复会话"""
        session = self.get_session(session_id)
        if session:
            session.is_paused = False
            session.last_active = datetime.now()

    async def create_background_task(
        self,
        name: str,
        task_type: str,
        execute: Callable
    ) -&gt; str:
        """
        创建后台任务

        Args:
            name: 任务名称
            task_type: 任务类型
            execute: 执行函数

        Returns:
            str: 任务 ID
        """
        task_id = str(uuid.uuid4())
        task = BackgroundTask(
            id=task_id,
            name=name,
            task_type=task_type
        )
        self._tasks[task_id] = task
        await self._task_queue.put((task_id, execute))
        return task_id

    def get_task(self, task_id: str) -&gt; Optional[BackgroundTask]:
        """获取后台任务"""
        return self._tasks.get(task_id)

    def list_tasks(self) -&gt; List[BackgroundTask]:
        """列出所有后台任务"""
        return sorted(
            self._tasks.values(),
            key=lambda t: t.created_at,
            reverse=True
        )

    async def _worker_loop(self):
        """工作循环"""
        while self._running:
            try:
                task_id, execute = await asyncio.wait_for(
                    self._task_queue.get(),
                    timeout=1.0
                )

                task = self._tasks.get(task_id)
                if not task:
                    continue

                task.status = "running"
                task.started_at = datetime.now()

                try:
                    result = await execute()
                    task.result = result
                    task.status = "completed"
                except Exception as e:
                    task.error = str(e)
                    task.status = "failed"

                task.completed_at = datetime.now()
                self._task_queue.task_done()

            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception:
                pass

    async def start_dreaming(self, duration_seconds: float = 60.0):
        """
        启动 "做梦" 模式（记忆整理）

        参考：claude-code/src/tasks/DreamTask/

        Args:
            duration_seconds: 做梦时长（秒）
        """
        self._mode = KairosMode.DREAMING
        print(f"Kairos dreaming started ({duration_seconds}s)")

        await asyncio.sleep(duration_seconds)

        self._mode = KairosMode.MONITORING
        print("Kairos dreaming completed")


class CronManager:
    """Cron 管理器 - 定时触发器"""

    def __init__(self):
        self._jobs: Dict[str, Dict[str, Any]] = {}
        self._running: bool = False

    def create_cron(
        self,
        name: str,
        schedule: str,
        callback: Callable
    ) -&gt; str:
        """
        创建定时任务

        Args:
            name: 任务名称
            schedule: Cron 表达式
            callback: 回调函数

        Returns:
            str: 任务 ID
        """
        cron_id = str(uuid.uuid4())
        self._jobs[cron_id] = {
            "name": name,
            "schedule": schedule,
            "callback": callback,
            "enabled": True
        }
        return cron_id

    def delete_cron(self, cron_id: str):
        """删除定时任务"""
        if cron_id in self._jobs:
            del self._jobs[cron_id]


class RemoteTriggerManager:
    """远程触发器管理器"""

    def __init__(self):
        self._triggers: Dict[str, Dict[str, Any]] = {}

    def create_remote_trigger(
        self,
        name: str,
        webhook_url: str,
        handler: Callable
    ) -&gt; str:
        """
        创建远程触发器

        Args:
            name: 触发器名称
            webhook_url: Webhook URL
            handler: 处理函数

        Returns:
            str: 触发器 ID
        """
        trigger_id = str(uuid.uuid4())
        self._triggers[trigger_id] = {
            "name": name,
            "webhook_url": webhook_url,
            "handler": handler,
            "enabled": True
        }
        return trigger_id


__all__ = [
    "ProactiveState",
    "KairosMode",
    "PersistentSession",
    "BackgroundTask",
    "ProactiveMode",
    "KairosDaemon",
    "CronManager",
    "RemoteTriggerManager",
]

