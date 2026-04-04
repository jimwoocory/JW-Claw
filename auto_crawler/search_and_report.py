#!/usr/bin/env python3
"""
简化版搜索脚本 - 搜索并生成报告
用于替代自动上传（RAGFlow API 需要登录）
"""

import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))

from searcher import NewsSearcher
from config import KEYWORDS
from datetime import datetime

def main():
    print("=" * 60)
    print("🔍 营销资讯搜索 - 生成报告")
    print("=" * 60)
    print()
    
    searcher = NewsSearcher()
    
    all_urls = {}
    
    for category, keywords in KEYWORDS.items():
        if category == "company":
            continue
        
        print(f"搜索: {category}")
        print("-" * 40)
        
        try:
            urls = searcher.search(keywords)
            all_urls[category] = urls
            
            print(f"找到 {len(urls)} 个链接:")
            for i, url in enumerate(urls[:5], 1):
                print(f"  {i}. {url}")
            
            if len(urls) > 5:
                print(f"  ... 还有 {len(urls) - 5} 个")
            
            print()
        except Exception as e:
            print(f"  ❌ 搜索失败: {e}")
            print()
    
    print("=" * 60)
    print("📝 生成报告")
    print("=" * 60)
    print()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"report_{timestamp}.md"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(f"# 营销资讯搜索报告\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for category, urls in all_urls.items():
            f.write(f"## {category}\n\n")
            for i, url in enumerate(urls, 1):
                f.write(f"{i}. {url}\n")
            f.write("\n")
    
    print(f"✅ 报告已保存: {report_file}")
    print()
    print("📋 接下来的操作:")
    print("  1. 打开报告文件查看")
    print("  2. 选择感兴趣的链接")
    print("  3. 在 RAGFlow 中手动上传到对应知识库")
    print()


if __name__ == "__main__":
    main()
