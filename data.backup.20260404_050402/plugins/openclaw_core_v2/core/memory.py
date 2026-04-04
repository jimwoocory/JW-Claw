
import uuid
import time
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Memory:
    id: str
    content: str
    source: str
    created_at: datetime
    importance: float = 0.5
    tags: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class MemoryManager:
    def __init__(self):
        self.memories = {}

    def add_memory(self, content, source="manual", importance=0.5, tags=None):
        memory_id = str(uuid.uuid4())
        memory = Memory(
            id=memory_id,
            content=content,
            source=source,
            created_at=datetime.now(),
            importance=importance,
            tags=tags or []
        )
        self.memories[memory_id] = memory
        return memory_id

    def list_memories(self, source=None, limit=100):
        memories = list(self.memories.values())
        if source:
            memories = [m for m in memories if m.source == source]
        memories.sort(key=lambda m: m.created_at, reverse=True)
        return memories[:limit]

    def search_memories(self, query, limit=10, min_importance=0.0):
        results = []
        query_lower = query.lower()
        for memory in self.memories.values():
            if memory.importance &lt; min_importance:
                continue
            if query_lower in memory.content.lower():
                results.append(memory)
        results.sort(key=lambda m: m.importance, reverse=True)
        return results[:limit]

    def compress_memories(self, max_age_days=30):
        cutoff = time.time() - (max_age_days * 86400)
        to_compress = []
        for memory_id, memory in list(self.memories.items()):
            if memory.created_at.timestamp() &lt; cutoff:
                to_compress.append(memory_id)
        for memory_id in to_compress:
            memory = self.memories[memory_id]
            memory.importance *= 0.5
        return len(to_compress)

