#!/usr/bin/env python3
"""
测试RAGFlow连接
"""

import sys
from pathlib import Path

from config import RAGFLOW_BASE_URL, RAGFLOW_API_KEY

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "ragflow-api-skill"))
from python.client import RAGFlow

def main():
    print("="*60)
    print("测试RAGFlow连接")
    print("="*60)
    print(f"Base URL: {RAGFLOW_BASE_URL}")
    print(f"API Key: {RAGFLOW_API_KEY[:10]}..." if len(RAGFLOW_API_KEY) > 10 else "API Key: (empty)")
    print()
    
    try:
        client = RAGFlow(
            base_url=RAGFLOW_BASE_URL,
            api_key=RAGFLOW_API_KEY
        )
        print("✅ 客户端初始化成功")
    except Exception as e:
        print(f"❌ 客户端初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n📋 测试连接...")
    try:
        result = client.test_connection()
        print(f"结果: {result}")
        if result['status'] == 'success':
            print(f"✅ 连接成功！知识库数量: {result['kb_count']}")
            
            print("\n📚 知识库列表:")
            kbs = client.list_knowledge_bases()
            for kb in kbs:
                print(f"  - {kb.name} (ID: {kb.id})")
                print(f"    文档: {kb.document_count}, Chunk: {kb.chunk_count}")
        else:
            print(f"❌ 连接失败: {result['message']}")
    except Exception as e:
        print(f"❌ 连接测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
