#!/usr/bin/env python3
"""
清理重复文档
"""

import sys
from pathlib import Path

from config import RAGFLOW_BASE_URL, RAGFLOW_API_KEY, KNOWLEDGE_BASE_IDS

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "ragflow-api-skill"))
from python.client import RAGFlow


def main():
    print("="*60)
    print("清理重复文档")
    print("="*60)
    
    try:
        client = RAGFlow(
            base_url=RAGFLOW_BASE_URL,
            api_key=RAGFLOW_API_KEY
        )
        print("✅ RAGFlow 客户端初始化成功")
    except Exception as e:
        print(f"❌ RAGFlow 客户端初始化失败: {e}")
        return
    
    for category, kb_id in KNOWLEDGE_BASE_IDS.items():
        if not kb_id:
            continue
        
        print(f"\n📋 处理知识库: {category}")
        
        try:
            docs = client.list_documents(kb_id)
            print(f"   找到 {len(docs)} 个文档")
            
            if docs:
                doc_ids = [doc.id for doc in docs]
                print(f"   删除所有文档...")
                try:
                    client._request('DELETE', f'/api/v1/datasets/{kb_id}/documents', json={'ids': doc_ids})
                    print(f"   ✅ 删除成功")
                except Exception as e:
                    print(f"   ⚠️  删除失败: {e}")
            else:
                print(f"   没有文档需要清理")
        
        except Exception as e:
            print(f"   ❌ 处理失败: {e}")
    
    print("\n" + "="*60)
    print("✅ 清理完成！")
    print("="*60)


if __name__ == "__main__":
    main()
