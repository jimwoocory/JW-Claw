
"""
Openclaw Core - 完整使用示例
"""

import sys
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 70)
print("🦞 Openclaw Core - 使用示例")
print("=" * 70)
print()

# ============================================================
# 示例 1：功能标志系统
# ============================================================

print("1️⃣  功能标志系统")
print("-" * 70)

from openclaw_core import (
    FEATURE_FLAGS,
    is_feature_enabled,
    enable_feature,
    disable_feature,
    feature,
    get_feature_status,
)

print("当前功能状态:")
status = get_feature_status()
for flag, enabled in status.items():
    icon = "✅" if enabled else "❌"
    print(f"  {icon} {flag}")

print()

@feature("RAGFLOW")
def query_knowledge_base(query):
    return f"查询 RAGFlow: {query}"

result = query_knowledge_base("什么是 AI？")
print(f"  RAGFlow 查询结果: {result}")

print()

# ============================================================
# 示例 2：权限系统
# ============================================================

print("2️⃣  权限系统")
print("-" * 70)

from openclaw_core import PermissionManager, PermissionMode

manager = PermissionManager()

print("添加权限规则...")
manager.add_rule("FileRead(*)", allow=True)
manager.add_rule("Bash(git *)", allow=True)
manager.add_rule("ClawTeam(*)", allow=True)
manager.add_rule("Bash(rm -rf *)", allow=False)
manager.add_rule("Skill(*-marketing)", allow=True)

print("  ✅ FileRead(*) - 允许")
print("  ✅ Bash(git *) - 允许")
print("  ✅ ClawTeam(*) - 允许")
print("  ❌ Bash(rm -rf *) - 拒绝")
print("  ✅ Skill(*-marketing) - 允许")

print()

print("检查权限...")
test_cases = [
    ("FileRead", {"path": "test.txt"}),
    ("Bash", {"command": "git status"}),
    ("Bash", {"command": "rm -rf /"}),
    ("ClawTeam", {"task": "开发新功能"}),
    ("Skill", {"name": "brand-marketing"}),
    ("Skill", {"name": "budget-management"}),
]

for tool_name, args in test_cases:
    allowed = manager.check_permission(tool_name, args)
    icon = "✅ 允许" if allowed else "❌ 拒绝"
    args_str = ", ".join([f"{k}={v}" for k, v in args.items()])
    print(f"  {tool_name}({args_str}): {icon}")

print()
print("4 种权限模式:")
for mode in PermissionMode:
    print(f"  - {mode.value}")

print()

# ============================================================
# 示例 3：启动优化
# ============================================================

print("3️⃣  启动优化")
print("-" * 70)

from openclaw_core import prefetch, get_optimizer
import time

def init_ragflow():
    """模拟 RAGFlow 初始化（需要 0.5 秒）"""
    time.sleep(0.5)
    return {"status": "ok", "service": "RAGFlow"}

def init_memory_lancedb():
    """模拟 memory-lancedb 初始化（需要 0.3 秒）"""
    time.sleep(0.3)
    return {"status": "ok", "service": "memory-lancedb"}

def init_astrbot():
    """模拟 AstrBot 初始化（需要 0.4 秒）"""
    time.sleep(0.4)
    return {"status": "ok", "service": "AstrBot"}

print("串行加载（模拟）...")
start = time.time()
result1 = init_ragflow()
result2 = init_memory_lancedb()
result3 = init_astrbot()
serial_time = time.time() - start
print(f"  总耗时: {serial_time:.2f} 秒")

print()
print("并行加载（使用 StartupOptimizer）...")
start = time.time()

# 立即开始预加载，不阻塞
prefetch("ragflow", init_ragflow)
prefetch("memory", init_memory_lancedb)
prefetch("astrbot", init_astrbot)

# 获取结果
optimizer = get_optimizer()
result1 = optimizer.get_result("ragflow")
result2 = optimizer.get_result("memory")
result3 = optimizer.get_result("astrbot")

parallel_time = time.time() - start
print(f"  总耗时: {parallel_time:.2f} 秒")
print(f"  加速: {(serial_time / parallel_time):.1f}x")

print()
print("加载状态:")
status = optimizer.get_status()
for name, s in status.items():
    icon = "✅" if s["completed"] else "⏳"
    print(f"  {icon} {name}: {'完成' if s['completed'] else '进行中'}")

optimizer.shutdown()

print()

# ============================================================
# 示例 4：任务系统
# ============================================================

print("4️⃣  任务系统")
print("-" * 70)

from openclaw_core import TaskManager, TaskType, TaskStatus

manager = TaskManager()

print("创建任务...")
task_id = manager.create_task(TaskType.LOCAL_SHELL, {"command": "echo 'Hello'"})
print(f"  任务 ID: {task_id}")

print()
print("列出任务...")
tasks = manager.list_tasks()
for task in tasks:
    status_icon = {
        TaskStatus.PENDING: "⏳",
        TaskStatus.RUNNING: "🔄",
        TaskStatus.COMPLETED: "✅",
        TaskStatus.FAILED: "❌",
        TaskStatus.CANCELLED: "🚫",
    }.get(task.status, "❓")
    print(f"  {status_icon} {task.id}: {task.type.value}")

print()

# ============================================================
# 示例 5：记忆系统
# ============================================================

print("5️⃣  记忆系统")
print("-" * 70)

from openclaw_core import MemoryManager

manager = MemoryManager()

print("添加记忆...")
memory_id = manager.add_memory(
    content="这是一条重要的记忆",
    source="manual",
    importance=0.8
)
print(f"  记忆 ID: {memory_id}")

print()
print("搜索记忆...")
results = manager.search_memories("重要", limit=5)
for memory in results:
    print(f"  - {memory.content}")

print()

# ============================================================
# 示例 6：Slash 命令系统
# ============================================================

print("6️⃣  Slash 命令系统")
print("-" * 70)

from openclaw_core import CommandRegistry

registry = CommandRegistry()

print("列出命令...")
commands = registry.list_commands()
for cmd in commands:
    print(f"  /{cmd.name} - {cmd.description}")

print()

# ============================================================
# 示例 7：Coordinator（多 Agent 协调）
# ============================================================

print("7️⃣  Coordinator（多 Agent 协调）")
print("-" * 70)

from openclaw_core import Coordinator

coordinator = Coordinator()

print("创建 Agent...")
agent_id = coordinator.create_agent(
    name="Developer",
    role="Senior Developer",
    capabilities=["code", "review", "test"]
)
print(f"  Agent ID: {agent_id}")

print()
print("创建团队...")
team_id = coordinator.create_team(
    name="DevTeam",
    description="开发团队",
    agent_ids=[agent_id]
)
print(f"  团队 ID: {team_id}")

print()
print("发送消息...")
message_id = coordinator.send_message(
    from_agent=agent_id,
    content="你好！",
    to_team=team_id
)
print(f"  消息 ID: {message_id}")

print()

# ============================================================
# 示例 8：插件系统
# ============================================================

print("8️⃣  插件系统")
print("-" * 70)

from openclaw_core import PluginManager

manager = PluginManager()

print("发现插件...")
discovered = manager.discover_plugins()
print(f"  发现 {len(discovered)} 个插件")

print()
print("列出插件...")
plugins = manager.list_plugins()
for plugin in plugins:
    print(f"  - {plugin.manifest.name} v{plugin.manifest.version}")

print()

# ============================================================
# 完成
# ============================================================

print("=" * 70)
print("✅ 示例完成！")
print("=" * 70)
print()
print("所有模块都是零风险的，只添加了新文件！")
print("你可以选择性地集成到你的 Openclaw 项目中。")

