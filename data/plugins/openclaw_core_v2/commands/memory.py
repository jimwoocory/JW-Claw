
from astrbot.api.event import AstrMessageEvent, filter


class MemoryCommands:
    def __init__(self, plugin):
        self.plugin = plugin

    @filter.command("oc_memory")
    async def list_memories(self, event: AstrMessageEvent):
        try:
            memories = self.plugin.memory_manager.list_memories(limit=20)
            lines = ["记忆列表", ""]
            if not memories:
                lines.append("暂无记忆")
            else:
                for i, memory in enumerate(memories, 1):
                    importance = "⭐" * int(memory.importance * 5)
                    lines.append(f"{i}. [{importance}] {memory.content[:50]}...")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取记忆列表失败: {e}")

    @filter.command("oc_memory_add")
    async def add_memory(self, event: AstrMessageEvent):
        content = event.message_str.strip()
        if not content:
            yield event.plain_result("请输入记忆内容，例如: /oc_memory_add 这是一条重要的记忆")
            return
        try:
            memory_id = self.plugin.memory_manager.add_memory(
                content=content,
                source="astrbot",
                importance=0.7
            )
            yield event.plain_result(f"✅ 已添加记忆 (ID: {memory_id})")
        except Exception as e:
            yield event.plain_result(f"添加记忆失败: {e}")

    @filter.command("oc_memory_search")
    async def search_memory(self, event: AstrMessageEvent):
        query = event.message_str.strip()
        if not query:
            yield event.plain_result("请输入搜索关键词，例如: /oc_memory_search 重要")
            return
        try:
            results = self.plugin.memory_manager.search_memories(query, limit=5)
            lines = [f"🔍 记忆搜索: {query}", ""]
            if not results:
                lines.append("未找到匹配的记忆")
            else:
                for i, memory in enumerate(results, 1):
                    importance = "⭐" * int(memory.importance * 5)
                    lines.append(f"{i}. [{importance}] {memory.content}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"搜索记忆失败: {e}")

