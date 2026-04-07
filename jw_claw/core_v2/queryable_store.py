from __future__ import annotations

from dataclasses import dataclass

from .memory_store import MemoryEntry, MemoryStore
from .schemas.task import Task, TaskStatus
from .task_store import TaskStore


@dataclass(frozen=True)
class TaskQuery:
    limit: int = 50
    status: TaskStatus | None = None
    text: str | None = None


@dataclass(frozen=True)
class MemoryQuery:
    limit: int = 20
    source: str | None = None
    text: str | None = None


class QueryableStore:
    """Read-only query facade across task and memory persistence layers."""

    def __init__(self, task_store: TaskStore, memory_store: MemoryStore):
        self.task_store = task_store
        self.memory_store = memory_store

    def load(self) -> None:
        self.task_store.load_persisted()

    def query_tasks(self, query: TaskQuery) -> list[Task]:
        self.load()
        if query.text:
            return self.task_store.search(query.text, limit=query.limit)
        return self.task_store.list_all(status=query.status, limit=query.limit)

    def query_memories(self, query: MemoryQuery) -> list[MemoryEntry]:
        if query.text:
            return self.memory_store.search_memories(query.text, limit=query.limit)
        return self.memory_store.list_memories(limit=query.limit, source=query.source)

    def get_memory_status_counts(self, query: MemoryQuery) -> dict[str, int]:
        return self.memory_store.get_memory_status_counts(limit=query.limit, source=query.source)
