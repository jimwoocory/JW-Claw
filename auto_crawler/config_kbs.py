#!/usr/bin/env python3
"""
快速配置脚本 - 一次性存储所有知识库 ID 到 Keychain
"""

import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))

from keychain_helper import set_password

SERVICE_NAME = "OpenClaw-AutoCrawler"

KB_IDS = {
    "compete": "66b5ea802ba511f1b7ce9b0369aab6e6",
    "industry": "9da27c0a2ba711f1b7ce9b0369aab6e6",
    "hotspot": "6d6aa8682ba811f1b7ce9b0369aab6e6",
    "social": "adcdc8ea2ba811f1b7ce9b0369aab6e6",
    "case": "d2a59a3a2ba811f1b7ce9b0369aab6e6",
    "company": "55b362fe2ba911f1b7ce9b0369aab6e6",
}

print("=" * 60)
print("🔐 存储知识库 ID 到 Keychain")
print("=" * 60)
print()

success_count = 0
fail_count = 0

for category, kb_id in KB_IDS.items():
    account = f"KB_ID_{category.upper()}"
    print(f"正在存储: {category:10s} -> {account}")
    
    if set_password(SERVICE_NAME, account, kb_id):
        print(f"  ✅ 成功")
        success_count += 1
    else:
        print(f"  ❌ 失败")
        fail_count += 1
    
    print()

print("=" * 60)
print(f"完成: 成功 {success_count}, 失败 {fail_count}")
print("=" * 60)

if fail_count == 0:
    print("\n✅ 所有配置已安全存储到 Keychain!")
else:
    print("\n⚠️  部分配置存储失败，请检查")
