
"""
基础使用示例
"""

import asyncio
import os
from pathlib import Path

# 添加项目路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from claude_flat.core import (
    QueryEngine,
    QueryEngineConfig,
)
from claude_flat.tools import (
    FileReadTool,
    FileWriteTool,
    FileEditTool,
    BashTool,
    GlobTool,
    GrepTool,
)


async def basic_example():
    """基础示例"""
    print("🦞 Claude Code Flat - 基础示例\n")

    config = QueryEngineConfig(
        model="claude-3-sonnet-20240229",
    )

    engine = QueryEngine(config)

    engine.register_tools([
        FileReadTool(),
        FileWriteTool(),
        FileEditTool(),
        BashTool(),
        GlobTool(),
        GrepTool(),
    ])

    engine.set_context(cwd=os.getcwd())

    engine.permission_manager.add_rule("FileRead(*)", allow=True)
    engine.permission_manager.add_rule("Glob(*)", allow=True)
    engine.permission_manager.add_rule("Grep(*)", allow=True)

    print("✅ Engine 初始化完成")
    print(f"📦 已注册工具: {list(engine.tools.keys())}")
    print()

    print("🔧 测试工具执行...")
    print()

    tool_context = engine._tool_context

    print("1️⃣ 测试 GlobTool:")
    glob_result = await GlobTool().execute(
        {"pattern": "*.md"},
        tool_context
    )
    print(f"   结果: {glob_result}")
    print()

    print("2️⃣ 测试 GrepTool:")
    grep_result = await GrepTool().execute(
        {"pattern": "TODO"},
        tool_context
    )
    print(f"   结果: {grep_result[:5]}...")
    print()

    print("✅ 示例完成！")


if __name__ == "__main__":
    asyncio.run(basic_example())

