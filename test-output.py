#!/opt/homebrew/bin/python3.12
"""测试输出管理器"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "ClawTeam-OpenClaw" / "scripts" / "daily-tasks"))

from output_manager import OutputManager

manager = OutputManager()

print("=" * 50)
print("测试输出管理器")
print("=" * 50)

test_md = Path("/Users/dianchi/Openclaw/test-content.md")
if test_md.exists():
    print(f"\n✅ 找到测试文件: {test_md}")
    saved = manager.organize_existing_file(str(test_md), "测试")
    print(f"\n✅ 成功保存 {len(saved)} 个文件!")
    for f in saved:
        print(f"   - {f}")
else:
    print(f"❌ 测试文件不存在: {test_md}")

print("\n" + "=" * 50)
print("查看输出目录:")
print("=" * 50)
outputs = manager.list_outputs()
for category, files in outputs.items():
    print(f"\n📁 {category}:")
    for f in files:
        print(f"   - {f}")
