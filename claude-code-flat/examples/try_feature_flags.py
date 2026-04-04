
"""
示例 1：功能标志系统
体验如何灵活开关功能
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from claude_flat.core import FEATURE_FLAGS, is_feature_enabled, enable_feature, disable_feature

print("🦞 功能标志系统演示\n")
print("当前功能标志状态：")
for flag, enabled in FEATURE_FLAGS.items():
    status = "✅" if enabled else "❌"
    print(f"  {status} {flag}")

print("\n---\n")
print("尝试禁用 TOOLS...")
disable_feature("TOOLS")
print(f"TOOLS 现在: {'✅' if is_feature_enabled('TOOLS') else '❌'}")

print("\n---\n")
print("尝试重新启用 TOOLS...")
enable_feature("TOOLS")
print(f"TOOLS 现在: {'✅' if is_feature_enabled('TOOLS') else '❌'}")

print("\n---\n")
print("✅ 功能标志系统演示完成！")
print("💡 这个设计可以让企业客户灵活选择需要的功能")

