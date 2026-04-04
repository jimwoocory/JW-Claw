#!/usr/bin/env python3
"""
测试配置是否正确
"""

import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))

from config import check_config, KNOWLEDGE_BASE_IDS, RAGFLOW_API_KEY, TAVILY_API_KEY

print("=" * 60)
print("🧪 配置测试")
print("=" * 60)
print()

print("1. API Key 检查")
print("-" * 40)
print(f"RAGFlow API Key: {'✅ 已配置' if RAGFLOW_API_KEY else '❌ 未配置'}")
print(f"Tavily API Key:  {'✅ 已配置' if TAVILY_API_KEY else '⚠️  未配置'}")
print()

print("2. 知识库 ID 检查")
print("-" * 40)
for category, kb_id in KNOWLEDGE_BASE_IDS.items():
    status = "✅" if kb_id else "❌"
    print(f"{status} {category:12s}: {kb_id or '未配置'}")
print()

print("3. 完整配置检查")
print("-" * 40)
result = check_config()
if result["complete"]:
    print("✅ 配置完整!")
else:
    print("❌ 配置不完整:")
    for issue in result["issues"]:
        print(f"   - {issue}")
print()

print("=" * 60)
