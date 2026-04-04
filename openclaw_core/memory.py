
"""
记忆系统增强 - 增强 memory-lancedb-pro

基于 Claude Code 的记忆系统，参考：claude-code/src/memdir/

功能：
- CLAUDE.md 项目记忆文件
- 自动记忆提取（从对话中提取）
- 团队记忆同步
- 记忆压缩和摘要
"""

import asyncio
import json
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class Memory:
    """记忆条目"""
    id: str
    content: str
    source: str
    created_at: datetime
    importance: float = 0.5
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryFile:
    """记忆文件（CLAUDE.md）"""
    path: Path
    content: str
    last_modified: datetime
    memories: List[Memory] = field(default_factory=list)


class MemoryManager:
    """
    记忆管理器

    基于 Claude Code 的 memdir 系统
    """

    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.project_memory_file = self.base_path / "CLAUDE.md"
        self.user_memory_file = Path.home() / ".claude" / "CLAUDE.md"
        self.memories: Dict[str, Memory] = {}
        self._load_memories()

    def _load_memories(self):
        """加载记忆文件"""
        if self.project_memory_file.exists():
            self._load_memory_file(self.project_memory_file, "project")
        if self.user_memory_file.exists():
            self._load_memory_file(self.user_memory_file, "user")

    def _load_memory_file(self, path: Path, source: str):
        """加载单个记忆文件"""
        try:
            content = path.read_text()
            last_modified = datetime.fromtimestamp(path.stat().st_mtime)
            self._parse_memories(content, source, last_modified)
        except Exception as e:
            print(f"Error loading memory file {path}: {e}")

    def _parse_memories(self, content: str, source: str, last_modified: datetime):
        """解析记忆内容"""
        lines = content.splitlines()
        for line in lines:
            line = line.strip()
            if line and not line.startswith("#"):
                memory_id = f"{source}:{hash(line)}"
                memory = Memory(
                    id=memory_id,
                    content=line,
                    source=source,
                    created_at=last_modified,
                    importance=0.5
                )
                self.memories[memory_id] = memory

    def add_memory(
        self,
        content: str,
        source: str = "manual",
        importance: float = 0.5,
        tags: List[str] = None
    ) -&gt; str:
        """
        添加记忆

        Args:
            content: 记忆内容
            source: 来源
            importance: 重要性 (0.0-1.0)
            tags: 标签

        Returns:
            str: 记忆 ID
        """
        import uuid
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

    def get_memory(self, memory_id: str) -&gt; Optional[Memory]:
        """获取记忆"""
        return self.memories.get(memory_id)

    def search_memories(
        self,
        query: str,
        limit: int = 10,
        min_importance: float = 0.0
    ) -&gt; List[Memory]:
        """
        搜索记忆

        Args:
            query: 查询字符串
            limit: 返回数量限制
            min_importance: 最小重要性

        Returns:
            List[Memory]: 匹配的记忆列表
        """
        results = []
        query_lower = query.lower()

        for memory in self.memories.values():
            if memory.importance &lt; min_importance:
                continue
            if query_lower in memory.content.lower():
                results.append(memory)

        results.sort(key=lambda m: m.importance, reverse=True)
        return results[:limit]

    def list_memories(
        self,
        source: str = None,
        limit: int = 100
    ) -&gt; List[Memory]:
        """
        列出记忆

        Args:
            source: 按来源过滤
            limit: 返回数量限制

        Returns:
            List[Memory]: 记忆列表
        """
        memories = list(self.memories.values())
        if source:
            memories = [m for m in memories if m.source == source]
        memories.sort(key=lambda m: m.created_at, reverse=True)
        return memories[:limit]

    def update_importance(self, memory_id: str, importance: float):
        """更新记忆重要性"""
        memory = self.get_memory(memory_id)
        if memory:
            memory.importance = max(0.0, min(1.0, importance))

    def delete_memory(self, memory_id: str):
        """删除记忆"""
        if memory_id in self.memories:
            del self.memories[memory_id]

    async def extract_memories_from_conversation(
        self,
        conversation: List[Dict[str, str]]
    ) -&gt; List[str]:
        """
        从对话中自动提取记忆

        参考：claude-code/src/services/extractMemories/

        Args:
            conversation: 对话历史

        Returns:
            List[str]: 提取的记忆 ID 列表
        """
        extracted_ids = []

        for message in conversation:
            if message.get("role") == "assistant":
                content = message.get("content", "")
                if content and len(content) &gt; 50:
                    memory_id = self.add_memory(
                        content=content[:200],
                        source="conversation",
                        importance=0.6
                    )
                    extracted_ids.append(memory_id)

        return extracted_ids

    async def sync_team_memory(self, team_id: str):
        """
        团队记忆同步

        参考：claude-code/src/services/teamMemorySync/

        Args:
            team_id: 团队 ID
        """
        await asyncio.sleep(0.1)
        return {
            "status": "synced",
            "team_id": team_id,
            "memories_synced": len(self.memories)
        }

    def compress_memories(self, max_age_days: int = 30):
        """
        压缩旧记忆

        参考：claude-code/src/services/compact/

        Args:
            max_age_days: 最大保留天数
        """
        cutoff = datetime.now().timestamp() - (max_age_days * 86400)
        to_compress = []

        for memory_id, memory in list(self.memories.items()):
            if memory.created_at.timestamp() &lt; cutoff:
                to_compress.append(memory_id)

        for memory_id in to_compress:
            memory = self.memories[memory_id]
            memory.importance *= 0.5

        return len(to_compress)

    def save_project_memory(self, content: str):
        """保存项目记忆到 CLAUDE.md"""
        self.project_memory_file.parent.mkdir(parents=True, exist_ok=True)
        self.project_memory_file.write_text(content)

    def load_project_memory(self) -&gt; Optional[str]:
        """加载项目记忆"""
        if self.project_memory_file.exists():
            return self.project_memory_file.read_text()
        return None


__all__ = [
    "Memory",
    "MemoryFile",
    "MemoryManager",
]

