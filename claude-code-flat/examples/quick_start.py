
"""
快速开始：所有示例一键运行
"""

import asyncio
import sys
from pathlib import Path

print("=" * 60)
print("🦞 Claude Code Flat - 快速体验")
print("=" * 60)
print()

print("选择要运行的示例：")
print("  1. 功能标志系统")
print("  2. 权限系统")
print("  3. 工具系统")
print("  4. 全部运行")
print()

choice = input("请输入选项 (1-4): ").strip()

if choice == "1":
    print("\n" + "=" * 60)
    print("示例 1：功能标志系统")
    print("=" * 60)
    exec(Path(__file__).with_name("try_feature_flags.py").read_text())
elif choice == "2":
    print("\n" + "=" * 60)
    print("示例 2：权限系统")
    print("=" * 60)
    exec(Path(__file__).with_name("try_permissions.py").read_text())
elif choice == "3":
    print("\n" + "=" * 60)
    print("示例 3：工具系统")
    print("=" * 60)
    exec(Path(__file__).with_name("try_tools.py").read_text())
elif choice == "4":
    print("\n" + "=" * 60)
    print("运行全部示例...")
    print("=" * 60)

    print("\n---\n")
    print("示例 1：功能标志系统")
    print("---\n")
    exec(Path(__file__).with_name("try_feature_flags.py").read_text())

    print("\n---\n")
    print("示例 2：权限系统")
    print("---\n")
    exec(Path(__file__).with_name("try_permissions.py").read_text())

    print("\n---\n")
    print("示例 3：工具系统")
    print("---\n")
    exec(Path(__file__).with_name("try_tools.py").read_text())
else:
    print("无效选项")

print()
print("=" * 60)
print("完成！")
print("=" * 60)

