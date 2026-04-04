"""
获取 RAGFlow 所有知识库列表 - 测试不同路径
"""

import sys
import requests

BASE_URL = "http://localhost:80"

paths_to_try = [
    "/api/v1/knowledgebases",
    "/api/v1/dataset",
    "/v1/knowledgebases",
    "/v1/dataset",
    "/knowledgebases",
    "/dataset"
]


def test_paths():
    """测试不同的 API 路径"""
    for path in paths_to_try:
        try:
            print(f"测试: {path}")
            response = requests.get(f"{BASE_URL}{path}", timeout=10)
            print(f"  HTTP {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  响应: {data}")
                if data.get("data"):
                    print("\n✅ 找到有效路径!")
                    return
        except Exception as e:
            print(f"  错误: {e}")
        print("-" * 40)


if __name__ == "__main__":
    test_paths()
