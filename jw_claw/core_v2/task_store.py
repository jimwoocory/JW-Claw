from __future__ import annotations

from copy import deepcopy
import json
import logging
from datetime import datetime
from pathlib import Path

from .schemas.task import Task, TaskStatus

logger = logging.getLogger("jw_claw.task_store")

DEFAULT_STORE_PATH = Path(__file__).parent.parent.parent / "logs" / "tasks"


class TaskStore:
    def __init__(self, store_path: Path | None = None):
        self._store_path = store_path or DEFAULT_STORE_PATH
        self._store_path.mkdir(parents=True, exist_ok=True)
        self._tasks: dict[str, Task] = {}

    def store(self, task: Task):
        stored_task = deepcopy(task)
        self._tasks[task.id] = stored_task
        self._persist(stored_task)
        logger.debug(f"Task stored: {task.id}")

    def get(self, task_id: str) -> Task | None:
        task = self._tasks.get(task_id)
        return deepcopy(task) if task else None

    def update(self, task: Task):
        stored_task = deepcopy(task)
        self._tasks[task.id] = stored_task
        self._persist(stored_task)

    def delete(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            file_path = self._store_path / f"{task_id}.json"
            if file_path.exists():
                file_path.unlink()
            return True
        return False

    def list_all(self, status: TaskStatus | None = None, limit: int = 50) -> list[Task]:
        tasks = list(self._tasks.values())
        if status:
            tasks = [t for t in tasks if t.status == status]
        tasks.sort(key=lambda t: t.created_at, reverse=True)
        return [deepcopy(task) for task in tasks[:limit]]

    def count(self) -> int:
        return len(self._tasks)

    def count_active(self) -> int:
        active_statuses = {
            TaskStatus.PENDING, TaskStatus.ROUTED, TaskStatus.PLANNING,
            TaskStatus.EXECUTING, TaskStatus.REVIEWING,
        }
        return sum(1 for t in self._tasks.values() if t.status in active_statuses)

    def count_by_status(self) -> dict[str, int]:
        counts = {}
        for status in TaskStatus:
            counts[status.value] = sum(1 for t in self._tasks.values() if t.status == status)
        return counts

    def count_by_domain(self) -> dict[str, int]:
        domains = {}
        for t in self._tasks.values():
            domains[t.domain] = domains.get(t.domain, 0) + 1
        return domains

    def search(self, query: str, limit: int = 20) -> list[Task]:
        q_lower = query.lower()
        results = []
        for task in self._tasks.values():
            if q_lower in task.intent.lower() or q_lower in task.domain.lower():
                results.append(task)
            elif any(q_lower in log.lower() for log in task.logs):
                results.append(task)
        results.sort(key=lambda t: t.created_at, reverse=True)
        return [deepcopy(task) for task in results[:limit]]

    def cleanup_old(self, max_age_days: int = 30, keep_min: int = 100) -> int:
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=max_age_days)
        to_remove = [
            tid for tid, t in self._tasks.items()
            if t.created_at < cutoff and t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED)
        ]
        while len(to_remove) > 0 and len(self._tasks) - len(to_remove) < keep_min:
            to_remove.pop()
        for tid in to_remove:
            self.delete(tid)
        return len(to_remove)

    def _persist(self, task: Task):
        try:
            file_path = self._store_path / f"{task.id}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(task.to_dict(), f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.warning(f"Task 持久化失败 {task.id}: {e}")

    def load_persisted(self) -> int:
        count = 0
        if not self._store_path.exists():
            return 0
        for file_path in self._store_path.glob("*.json"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                task = self._dict_to_task(data)
                if task and task.id not in self._tasks:
                    self._tasks[task.id] = task
                    count += 1
            except Exception as e:
                logger.warning(f"加载任务失败 {file_path}: {e}")
        return count

    @staticmethod
    def _dict_to_task(data: dict) -> Task | None:
        try:
            from .schemas.task import PlanStep, TaskPriority
            plan_steps = []
            for step_data in data.get("plan", []):
                step = PlanStep(
                    step_id=step_data.get("step_id", 0),
                    action=step_data.get("action", ""),
                    tool=step_data.get("tool", ""),
                    params=step_data.get("params", {}),
                    description=step_data.get("description", ""),
                    depends_on=step_data.get("depends_on", []),
                    status=TaskStatus(step_data.get("status", "pending")),
                    result=step_data.get("result"),
                    error=step_data.get("error"),
                )
                plan_steps.append(step)

            created_at_str = data.get("created_at")
            created_at = datetime.fromisoformat(created_at_str) if created_at_str else datetime.now()

            started_at_str = data.get("started_at")
            started_at = datetime.fromisoformat(started_at_str) if started_at_str else None

            completed_at_str = data.get("completed_at")
            completed_at = datetime.fromisoformat(completed_at_str) if completed_at_str else None

            task = Task(
                id=data.get("id", ""),
                parent_message_id=data.get("parent_message_id", ""),
                domain=data.get("domain", "general"),
                intent=data.get("intent", ""),
                status=TaskStatus(data.get("status", "pending")),
                priority=TaskPriority(data.get("priority", "normal")),
                plan=plan_steps,
                result=data.get("result"),
                error=data.get("error"),
                metadata=data.get("metadata", {}),
                created_at=created_at,
                started_at=started_at,
                completed_at=completed_at,
                logs=data.get("logs", []),
            )
            return task
        except Exception:
            return None
