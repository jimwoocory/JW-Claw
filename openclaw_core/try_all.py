
"""
Openclaw Core - 综合体验脚本

一次性体验所有 4 个新模块：
1. 功能标志系统
2. 统一工具工厂
3. 权限系统
4. 启动优化
"""

import sys
from pathlib import Path

# 添加父目录到 Python 路径
sys.path.insert(0, str(Path.cwd().parent))

import asyncio
import time

print("=" * 70)
print("🦞 Openclaw Core - 综合体验")
print("=" * 70)
print()

# ============================================================
# 体验 1：功能标志系统
# ============================================================

print("1️⃣  功能标志系统")
print("-" * 70)

from openclaw_core import (
    FEATURE_FLAGS,
    is_feature_enabled,
    enable_feature,
    disable_feature,
    get_feature_status,
    feature,
)

print("当前所有功能状态：")
status = get_feature_status()
for flag, enabled in status.items():
    icon = "✅" if enabled else "❌"
    print(f"  {icon} {flag}")

print()
print("尝试禁用 ASTRBOT...")
disable_feature("ASTRBOT")
print(f"ASTRBOT 现在: {'✅' if is_feature_enabled('ASTRBOT') else '❌'}")

print()
print("尝试重新启用 ASTRBOT...")
enable_feature("ASTRBOT")
print(f"ASTRBOT 现在: {'✅' if is_feature_enabled('ASTRBOT') else '❌'}")

print()
print("装饰器示例：")


@feature("RAGFLOW")
def query_knowledge_base(query):
    return f"查询 RAGFlow: {query}"


result = query_knowledge_base("什么是 AI？")
print(f"  RAGFLOW 开启时调用结果: {result}")

print()

# ============================================================
# 体验 2：统一工具工厂
# ============================================================

print("2️⃣  统一工具工厂")
print("-" * 70)

from openclaw_core import ToolConfig, ToolContext, build_skill


class DataAnalyticsInput:
    def __init__(self, query, data_source="default"):
        self.query = query
        self.data_source = data_source


async def execute_data_analytics(args, context):
    print(f"  执行数据分析: {args['query']}")
    print(f"  数据源: {args['data_source']}")
    print(f"  工作目录: {context.cwd}")
    return {"result": "数据分析完成", "data": [1, 2, 3, 4, 5]}


@build_skill(ToolConfig(
    name="data-analytics",
    description="数据分析技能",
    input_schema=DataAnalyticsInput,
    execute=execute_data_analytics,
))
class DataAnalyticsSkill:
    pass


print("创建 DataAnalyticsSkill 实例...")
skill = DataAnalyticsSkill()
print(f"  技能名称: {skill.name}")
print(f"  技能描述: {skill.description}")

print()
print("执行技能...")
context = ToolContext(cwd=str(Path.cwd()))
result = asyncio.run(skill.execute(
    {"query": "SELECT * FROM users", "data_source": "production"},
    context
))
print(f"  执行结果: {result}")

print()

# ============================================================
# 体验 3：权限系统
# ============================================================

print("3️⃣  权限系统")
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
# 体验 4：启动优化
# ============================================================

print("4️⃣  启动优化（并行预加载）")
print("-" * 70)

from openclaw_core import prefetch, get_optimizer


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
print("=" * 70)
print("✅ 体验完成！")
print("=" * 70)
print()
print("所有模块都是零风险的，只添加了新文件！")
print("你可以选择性地集成到你的 Openclaw 项目中。")

