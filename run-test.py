#!/opt/homebrew/bin/python3.12
"""测试输出管理器"""

import sys
from pathlib import Path

script_dir = Path("/Users/dianchi/Openclaw/ClawTeam-OpenClaw/scripts/daily-tasks")
sys.path.insert(0, str(script_dir))

from output_manager import OutputManager

print("=" * 60)
print("测试输出管理器 - PDF 生成（使用 textutil + Gemini 方案）")
print("=" * 60)

manager = OutputManager()

test_md = Path("/Users/dianchi/Openclaw/test-content.md")
if test_md.exists():
    print(f"\n✅ 找到测试文件: {test_md}")
    saved = manager.organize_existing_file(str(test_md), "测试")
    print(f"\n✅ 成功保存 {len(saved)} 个文件!")
    for f in saved:
        print(f"   - {f}")
else:
    print(f"❌ 测试文件不存在: {test_md}")
    print("正在创建测试文件...")
    
    test_content = """# 测试内容 - 创意文案

这是一个测试文件，用于验证输出管理器的功能。

## 品牌标语

- **方案一**：创新驱动，引领未来
- **方案二**：品质至上，服务第一
- **方案三**：科技改变生活

## 社交媒体文案

### 微信公众号
> 各位亲爱的用户，今天我们带来了全新的产品体验！

### 微博
🎉 新品发布！快来体验吧！

#新品发布 #创新科技

### 小红书
✨ 亲测好用！这个产品真的太棒了！

---

**测试日期**: 2026-03-28
"""
    test_md.write_text(test_content, encoding="utf-8")
    print(f"✅ 已创建测试文件: {test_md}")
    saved = manager.organize_existing_file(str(test_md), "测试")
    print(f"\n✅ 成功保存 {len(saved)} 个文件!")
    for f in saved:
        print(f"   - {f}")

print("\n" + "=" * 60)
print("查看输出目录:")
print("=" * 60)
outputs = manager.list_outputs()
for category, files in outputs.items():
    print(f"\n📁 {category}:")
    for f in files:
        print(f"   - {f}")

print("\n" + "=" * 60)
print(f"输出目录: {manager.base_dir}")
print("=" * 60)
