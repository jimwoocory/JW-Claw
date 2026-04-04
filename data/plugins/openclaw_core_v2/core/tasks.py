
import uuid
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime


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

