#!/usr/bin/env python3
"""
本地数据保存器 - 只保存到本地，不上传到知识库
支持多种格式：HTML、JSON、Markdown
"""

import os
import json
from datetime import datetime
from pathlib import Path
from html import escape

from config import (
    TAVILY_API_KEY,
    KEYWORDS,
    MAX_RESULTS_PER_KEYWORD,
)
from searcher import NewsSearcher


BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


def save_as_html(results, category, keyword, output_dir):
    """保存为HTML格式"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(category.upper())}: {escape(keyword)}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; }}
        h1 {{ color: #333; border-bottom: 2px solid #007aff; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; }}
        h3 {{ color: #666; }}
        .meta {{ background: #f5f5f5; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
        .meta-item {{ margin: 5px 0; }}
        .result {{ border: 1px solid #e0e0e0; border-radius: 8px; padding: 20px; margin-bottom: 20px; }}
        .source {{ color: #007aff; text-decoration: none; }}
        .content {{ white-space: pre-wrap; }}
        hr {{ border: none; border-top: 1px solid #e0e0e0; margin: 20px 0; }}
    </style>
</head>
<body>
    <h1>{escape(category.upper())}: {escape(keyword)}</h1>
    <div class="meta">
        <div class="meta-item"><strong>搜索时间:</strong> {escape(timestamp)}</div>
        <div class="meta-item"><strong>搜索类别:</strong> {escape(category)}</div>
        <div class="meta-item"><strong>结果数量:</strong> {len(results)}</div>
    </div>
    <hr>
"""
    
    for i, result in enumerate(results, 1):
        html += f"""
    <div class="result">
        <h2>结果 {i}: {escape(result.get('title', '无标题'))}</h2>
        <div class="meta">
            <div class="meta-item"><strong>来源:</strong> <a href="{escape(result.get('url', '#'))}" class="source" target="_blank">{escape(result.get('url', '无链接'))}</a></div>
            <div class="meta-item"><strong>发布时间:</strong> {escape(result.get('published_date', '未知'))}</div>
        </div>
        
        <h3>摘要</h3>
        <div class="content">{escape(result.get('content', '无内容'))}</div>
"""
        
        if result.get('raw_content'):
            html += f"""
        <h3>完整内容</h3>
        <div class="content">{escape(result.get('raw_content')[:2000])}</div>
"""
        
        html += "    </div>\n    <hr>\n"
    
    html += """
</body>
</html>
"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_keyword = keyword.replace(" ", "_").replace("/", "_")[:50]
    filename = f"{category}_{safe_keyword}_{timestamp}.html"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    
    return filepath


def save_as_json(results, category, keyword, output_dir):
    """保存为JSON格式"""
    data = {
        "category": category,
        "keyword": keyword,
        "search_time": datetime.now().isoformat(),
        "result_count": len(results),
        "results": results
    }
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_keyword = keyword.replace(" ", "_").replace("/", "_")[:50]
    filename = f"{category}_{safe_keyword}_{timestamp}.json"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return filepath


def save_as_markdown(results, category, keyword, output_dir):
    """保存为Markdown格式"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    md = f"# {category.upper()}: {keyword}\n\n"
    md += f"**搜索时间**: {timestamp}\n\n"
    md += f"**搜索类别**: {category}\n\n"
    md += f"**结果数量**: {len(results)}\n\n"
    md += "---\n\n"
    
    for i, result in enumerate(results, 1):
        md += f"## 结果 {i}: {result.get('title', '无标题')}\n\n"
        md += f"**来源**: [{result.get('url', '无链接')}]({result.get('url', '#')})\n\n"
        md += f"**发布时间**: {result.get('published_date', '未知')}\n\n"
        md += "### 摘要\n\n"
        md += f"{result.get('content', '无内容')}\n\n"
        
        if result.get('raw_content'):
            md += "### 完整内容\n\n"
            md += f"{result.get('raw_content')[:2000]}\n\n"
        
        md += "---\n\n"
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_keyword = keyword.replace(" ", "_").replace("/", "_")[:50]
    filename = f"{category}_{safe_keyword}_{timestamp}.md"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md)
    
    return filepath


def process_category(category, searcher, formats=None, output_dir=None):
    """处理一个类别的搜索并保存到本地"""
    if formats is None:
        formats = ["html", "json"]
    
    if output_dir is None:
        output_dir = DATA_DIR / category
        output_dir.mkdir(exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"处理类别: {category.upper()}")
    print(f"保存格式: {', '.join(formats)}")
    print(f"输出目录: {output_dir}")
    print(f"{'='*60}")
    
    keywords = KEYWORDS.get(category, [])
    if not keywords:
        print(f"⚠️  跳过: {category} 没有配置关键词")
        return
    
    for keyword in keywords:
        print(f"\n📝 搜索关键词: {keyword}")
        
        try:
            results = searcher.search_with_details(keyword, max_results=MAX_RESULTS_PER_KEYWORD)
            print(f"✅ 找到 {len(results)} 条结果")
            
            if not results:
                print(f"⚠️  没有找到结果，跳过")
                continue
            
            saved_files = []
            
            if "html" in formats:
                html_path = save_as_html(results, category, keyword, output_dir)
                saved_files.append(f"HTML: {html_path.name}")
            
            if "json" in formats:
                json_path = save_as_json(results, category, keyword, output_dir)
                saved_files.append(f"JSON: {json_path.name}")
            
            if "markdown" in formats or "md" in formats:
                md_path = save_as_markdown(results, category, keyword, output_dir)
                saved_files.append(f"Markdown: {md_path.name}")
            
            print(f"✅ 已保存: {', '.join(saved_files)}")
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()


def main(category=None, formats=None):
    """主函数"""
    print("="*60)
    print("OpenClaw 本地数据保存器")
    print("="*60)
    
    try:
        searcher = NewsSearcher()
        print("✅ 搜索器初始化成功")
    except Exception as e:
        print(f"❌ 搜索器初始化失败: {e}")
        return
    
    if category:
        print(f"\n📋 开始处理单个类别: {category}")
        if category in KEYWORDS:
            process_category(category, searcher, formats=formats)
        else:
            print(f"⚠️  类别 {category} 不存在或未配置关键词")
    else:
        print("\n📋 开始处理所有类别...")
        for cat in KEYWORDS.keys():
            process_category(cat, searcher, formats=formats)
    
    print("\n" + "="*60)
    print(f"✅ 所有任务处理完成！数据保存在: {DATA_DIR}")
    print("="*60)


if __name__ == "__main__":
    import sys
    
    category = None
    formats = ["html", "json"]
    
    if len(sys.argv) > 1:
        category = sys.argv[1]
    if len(sys.argv) > 2:
        formats = sys.argv[2].split(",")
    
    main(category, formats)
