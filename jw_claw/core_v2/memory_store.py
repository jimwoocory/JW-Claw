from __future__ import annotations

import json
import logging
import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("jw_claw.memory_store")

DEFAULT_MEMORY_STORE_PATH = Path(__file__).parent.parent.parent / "logs" / "memories"


@dataclass
class MemoryEntry:
    id: str
    content: str
    source: str
    created_at: datetime
    importance: float = 0.5
    tags: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    last_accessed_at: datetime | None = None
    access_count: int = 0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "source": self.source,
            "created_at": self.created_at.isoformat(),
            "importance": self.importance,
            "tags": list(self.tags),
            "metadata": deepcopy(self.metadata),
            "last_accessed_at": self.last_accessed_at.isoformat() if self.last_accessed_at else None,
            "access_count": self.access_count,
        }


class MemoryStore:
    def __init__(self, store_path: Path | None = None):
        self._store_path = store_path or DEFAULT_MEMORY_STORE_PATH
        self._store_path.mkdir(parents=True, exist_ok=True)
        self._memories: dict[str, MemoryEntry] = {}
        self.load_persisted()

    def add_memory(
        self,
        content: str,
        source: str = "manual",
        importance: float = 0.5,
        tags: list[str] | None = None,
        metadata: dict | None = None,
    ) -> str:
        memory_id = str(uuid.uuid4())[:12]
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            source=source,
            created_at=datetime.now(),
            importance=importance,
            tags=tags or [],
            metadata=metadata or {},
        )
        self._memories[memory_id] = entry
        self._persist(entry)
        return memory_id

    def list_memories(self, limit: int = 20, source: str | None = None) -> list[MemoryEntry]:
        memories = list(self._memories.values())
        if source:
            memories = [m for m in memories if m.source == source]
        memories.sort(key=lambda m: m.created_at, reverse=True)
        return [deepcopy(memory) for memory in memories[:limit]]

    def search_memories(self, query: str, limit: int = 10) -> list[MemoryEntry]:
        q_lower = query.lower()
        results = [m for m in self._memories.values() if q_lower in m.content.lower()]
        results.sort(key=lambda m: (m.importance, m.created_at), reverse=True)
        selected = results[:limit]
        self._touch_memories(selected)
        return [deepcopy(memory) for memory in selected]

    def promote_memory(self, memory_id: str, reason: str | None = None) -> bool:
        entry = self._memories.get(memory_id)
        if not entry:
            return False
        entry.metadata = deepcopy(entry.metadata)
        entry.metadata["memory_tier"] = "promoted"
        entry.metadata["promoted_at"] = datetime.now().isoformat()
        if reason:
            entry.metadata["promotion_reason"] = reason
        self._persist(entry)
        return True

    def get_memory_status(self, memory: MemoryEntry, now: datetime | None = None) -> str:
        now = now or datetime.now()
        age_hours = max(0.0, (now - memory.created_at).total_seconds() / 3600)
        recent_hours = age_hours
        if memory.last_accessed_at:
            recent_hours = max(0.0, (now - memory.last_accessed_at).total_seconds() / 3600)

        tier = str(memory.metadata.get("memory_tier", "")).lower()
        if tier == "promoted" or (memory.importance >= 0.75 and memory.access_count >= 2):
            return "长期沉淀候选"
        if recent_hours <= 72 or age_hours <= 24:
            return "最近活跃"
        if age_hours >= 168 and memory.access_count == 0 and memory.importance < 0.7:
            return "待刷新"
        return "稳定跟进"

    def get_memory_status_counts(
        self,
        limit: int = 50,
        source: str | None = None,
    ) -> dict[str, int]:
        memories = self.list_memories(limit=limit, source=source)
        counts: dict[str, int] = {}
        for memory in memories:
            status = self.get_memory_status(memory)
            counts[status] = counts.get(status, 0) + 1
        return counts

    def load_persisted(self) -> int:
        count = 0
        for file_path in self._store_path.glob("*.json"):
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                entry = MemoryEntry(
                    id=data["id"],
                    content=data["content"],
                    source=data.get("source", "manual"),
                    created_at=datetime.fromisoformat(data["created_at"]),
                    importance=float(data.get("importance", 0.5)),
                    tags=data.get("tags", []),
                    metadata=data.get("metadata", {}),
                    last_accessed_at=(
                        datetime.fromisoformat(data["last_accessed_at"])
                        if data.get("last_accessed_at")
                        else None
                    ),
                    access_count=int(data.get("access_count", 0)),
                )
                if entry.id not in self._memories:
                    self._memories[entry.id] = entry
                    count += 1
            except Exception as exc:
                logger.warning(f"加载记忆失败 {file_path}: {exc}")
        return count

    def _touch_memories(self, memories: list[MemoryEntry]):
        touched_at = datetime.now()
        for memory in memories:
            memory.access_count += 1
            memory.last_accessed_at = touched_at
            self._persist(memory)

    def _persist(self, entry: MemoryEntry):
        try:
            file_path = self._store_path / f"{entry.id}.json"
            file_path.write_text(
                json.dumps(entry.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception as exc:
            logger.warning(f"记忆持久化失败 {entry.id}: {exc}")
