
"""
示例 2：权限系统
体验 4 种权限模式
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from claude_flat.core import PermissionManager, PermissionMode

print("🦞 权限系统演示\n")

perms = PermissionManager()

print("1️⃣  DEFAULT 模式（每个操作都询问）")
perms.mode = PermissionMode.DEFAULT
print(f"   模式: {perms.mode.value}")

print("\n---\n")

print("2️⃣  添加权限规则")
perms.add_rule("FileRead(*)", allow=True)
perms.add_rule("Bash(git *)", allow=True)
perms.add_rule("Bash(rm -rf *)", allow=False)
print("   添加规则:")
print("   - FileRead(*) - 允许")
print("   - Bash(git *) - 允许")
print("   - Bash(rm -rf *) - 拒绝")

print("\n---\n")

print("3️⃣  检查权限")
test_cases = [
    ("FileRead", {"path": "test.txt"}),
    ("Bash", {"command": "git status"}),
    ("Bash", {"command": "rm -rf /"}),
    ("Bash", {"command": "npm install"}),
]

for tool_name, args in test_cases:
    allowed = perms.check_permission(tool_name, args)
    status = "✅ 允许" if allowed else "❌ 拒绝"
    print(f"   {tool_name}({args}): {status}")

print("\n---\n")

print("4️⃣  BYPASS 模式（全部允许）")
perms.mode = PermissionMode.BYPASS
for tool_name, args in test_cases:
    allowed = perms.check_permission(tool_name, args)
    status = "✅ 允许" if allowed else "❌ 拒绝"
    print(f"   {tool_name}({args}): {status}")

print("\n---\n")

print("✅ 权限系统演示完成！")
print("💡 4 种模式：DEFAULT、PLAN、BYPASS、AUTO")

