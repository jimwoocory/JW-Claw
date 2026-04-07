from copy import deepcopy
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    ROUTED = "routed"
    PLANNING = "planning"
    EXECUTING = "executing"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class PlanStep:
    step_id: int = 0
    action: str = ""
    tool: str = ""
    params: dict = field(default_factory=dict)
    description: str = ""
    depends_on: list[int] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "step_id": self.step_id,
            "action": self.action,
            "tool": self.tool,
            "params": deepcopy(self.params),
            "description": self.description,
            "depends_on": list(self.depends_on),
            "status": self.status.value,
            "result": str(self.result) if self.result else None,
            "error": self.error,
        }


@dataclass
class Task:
    id: str = ""
    parent_message_id: str = ""
    domain: str = "general"
    intent: str = ""
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.NORMAL
    plan: list[PlanStep] = field(default_factory=list)
    result: Any = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    logs: list[str] = field(default_factory=list)

    def add_log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")

    def transition(self, new_status: TaskStatus):
        old_status = self.status
        self.status = new_status
        self.add_log(f"状态变更: {old_status.value} → {new_status.value}")
        if new_status == TaskStatus.EXECUTING and not self.started_at:
            self.started_at = datetime.now()
        elif new_status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.REJECTED):
            self.completed_at = datetime.now()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "parent_message_id": self.parent_message_id,
            "domain": self.domain,
            "intent": self.intent,
            "status": self.status.value,
            "priority": self.priority.value,
            "plan": [s.to_dict() for s in self.plan],
            "result": str(self.result) if self.result else None,
            "error": self.error,
            "metadata": deepcopy(self.metadata),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "logs": list(self.logs[-20:] if len(self.logs) > 20 else self.logs),
        }

    def __repr__(self):
        return f"Task(id={self.id[:8]}, domain={self.domain}, status={self.status.value})"
