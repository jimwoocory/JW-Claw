from __future__ import annotations

import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum


class ScheduleStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"


@dataclass
class ScheduledTask:
    schedule_id: str
    command_name: str
    prompt: str = ""
    interval_minutes: int = 60
    status: ScheduleStatus = ScheduleStatus.ACTIVE
    next_run_at: datetime = field(default_factory=datetime.now)
    last_run_at: datetime | None = None
    run_count: int = 0
    metadata: dict = field(default_factory=dict)


class ScheduledTaskStore:
    def __init__(self):
        self._items: dict[str, ScheduledTask] = {}

    def store(self, item: ScheduledTask) -> None:
        self._items[item.schedule_id] = deepcopy(item)

    def get(self, schedule_id: str) -> ScheduledTask | None:
        item = self._items.get(schedule_id)
        return deepcopy(item) if item else None

    def list_all(self, limit: int = 50, status: ScheduleStatus | None = None) -> list[ScheduledTask]:
        items = list(self._items.values())
        if status:
            items = [item for item in items if item.status == status]
        items.sort(key=lambda item: item.next_run_at)
        return [deepcopy(item) for item in items[:limit]]


class ScheduledTaskService:
    def __init__(self, store: ScheduledTaskStore | None = None):
        self.store = store or ScheduledTaskStore()

    def create_schedule(
        self,
        command_name: str,
        prompt: str = "",
        interval_minutes: int = 60,
        metadata: dict | None = None,
    ) -> ScheduledTask:
        item = ScheduledTask(
            schedule_id=str(uuid.uuid4())[:12],
            command_name=command_name,
            prompt=prompt,
            interval_minutes=max(1, int(interval_minutes)),
            next_run_at=datetime.now() + timedelta(minutes=max(1, int(interval_minutes))),
            metadata=deepcopy(metadata or {}),
        )
        self.store.store(item)
        return self.store.get(item.schedule_id)

    def list_schedules(self, limit: int = 20, status: ScheduleStatus | None = None) -> list[ScheduledTask]:
        return self.store.list_all(limit=limit, status=status)

    def pause_schedule(self, schedule_id: str) -> ScheduledTask:
        item = self.store.get(schedule_id)
        if not item:
            raise KeyError(f"计划任务不存在: {schedule_id}")
        item.status = ScheduleStatus.PAUSED
        self.store.store(item)
        return self.store.get(schedule_id)

    def resume_schedule(self, schedule_id: str) -> ScheduledTask:
        item = self.store.get(schedule_id)
        if not item:
            raise KeyError(f"计划任务不存在: {schedule_id}")
        item.status = ScheduleStatus.ACTIVE
        if item.next_run_at < datetime.now():
            item.next_run_at = datetime.now() + timedelta(minutes=item.interval_minutes)
        self.store.store(item)
        return self.store.get(schedule_id)

    def mark_run(self, schedule_id: str) -> ScheduledTask:
        item = self.store.get(schedule_id)
        if not item:
            raise KeyError(f"计划任务不存在: {schedule_id}")
        item.last_run_at = datetime.now()
        item.run_count += 1
        item.next_run_at = item.last_run_at + timedelta(minutes=item.interval_minutes)
        self.store.store(item)
        return self.store.get(schedule_id)
