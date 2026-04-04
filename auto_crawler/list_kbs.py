"""
获取 RAGFlow 所有知识库列表
"""

import sys
import requests

BASE_URL = "http://localhost:80"


def list_knowledge_bases():
    """获取所有知识库"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/dataset", timeout=10)
        print(f"HTTP {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("\n知识库列表：")
            print("=" * 60)
            datasets = data.get("data", [])
            if not datasets:
                print("暂无知识库")
                return
            for i, ds in enumerate(datasets, 1):
                print(f"{i}. 名称: {ds.get('name', 'N/A')}")
                print(f"   ID: {ds.get('id', 'N/A')}")
                print(f"   文档数: {ds.get('document_count', 0)}")
                print("-" * 40)
        else:
            print(f"响应: {response.text}")
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    list_knowledge_bases()
