
"""
示例 3：工具系统
体验工具工厂模式
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from claude_flat.core import ToolContext
from claude_flat.tools import (
    FileReadTool,
    FileWriteTool,
    GlobTool,
    GrepTool,
)

print("🦞 工具系统演示\n")

context = ToolContext(cwd=str(Path(__file__).parent.parent))

print("1️⃣  测试 GlobTool")
print("   搜索 *.md 文件...")
glob_result = asyncio.run(GlobTool().execute({"pattern": "*.md"}, context))
print(f"   结果: {glob_result}")

print("\n---\n")

print("2️⃣  测试 GrepTool")
print("   搜索 'TODO'...")
grep_result = asyncio.run(GrepTool().execute({"pattern": "TODO"}, context))
print(f"   结果: {grep_result[:5]}...")

print("\n---\n")

print("3️⃣  测试 FileWriteTool")
test_file = Path(__file__).parent.parent / "test_output.txt"
print(f"   写入测试文件: {test_file}")
write_result = asyncio.run(FileWriteTool().execute({
    "path": str(test_file),
    "content": "Hello from claude-code-flat!\n"
}, context))
print(f"   结果: {write_result}")

print("\n---\n")

print("4️⃣  测试 FileReadTool")
print("   读取测试文件...")
read_result = asyncio.run(FileReadTool().execute({"path": str(test_file)}, context))
print(f"   结果:\n{read_result}")

print("\n---\n")

print("🧹  清理测试文件...")
test_file.unlink(missing_ok=True)

print("\n---\n")

print("✅ 工具系统演示完成！")
print("💡 所有工具都使用统一的 build_tool 工厂模式")

