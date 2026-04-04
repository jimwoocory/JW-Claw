#!/usr/bin/env python3
"""
自动抓取并上传到RAGFlow知识库
- 使用Tavily搜索内容
- 保存为临时HTML文件
- 使用RAGFlow API上传到对应知识库
- 完全自动化
"""

import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from html import escape

from config import (
    RAGFLOW_BASE_URL,
    RAGFLOW_API_KEY,
    TAVILY_API_KEY,
    KNOWLEDGE_BASE_IDS,
    KEYWORDS,
    MAX_RESULTS_PER_KEYWORD,
)
from searcher import NewsSearcher

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "ragflow-api-skill"))
from python.client import RAGFlow


def create_html_content(results, category, keyword):
    """将搜索结果转换为HTML格式"""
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
    return html


def upload_to_ragflow(kb_id, file_path, client):
    """上传文件到RAGFlow知识库并自动解析"""
    try:
        doc = client.upload_document(kb_id, file_path)
        print(f"✅ 上传成功: {doc.name} (ID: {doc.id})")
        
        print(f"🔄 开始解析文档...")
        try:
            client.parse_documents(kb_id, [doc.id])
            print(f"✅ 解析任务已启动")
        except Exception as parse_err:
            print(f"⚠️  解析启动失败（文档会在后台自动解析）: {parse_err}")
        
        return doc
    except Exception as e:
        print(f"❌ 上传失败: {e}")
        return None


def process_category(category, client, searcher):
    """处理一个类别的搜索和上传"""
    print(f"\n{'='*60}")
    print(f"处理类别: {category.upper()}")
    print(f"{'='*60}")
    
    kb_id = KNOWLEDGE_BASE_IDS.get(category)
    if not kb_id:
        print(f"⚠️  跳过: {category} 知识库ID未配置")
        return
    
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
            
            html_content = create_html_content(results, category, keyword)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_keyword = keyword.replace(" ", "_").replace("/", "_")[:50]
            filename = f"{category}_{safe_keyword}_{timestamp}.html"
            
            temp_dir = tempfile.gettempdir()
            temp_file = Path(temp_dir) / filename
            
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(html_content)
            
            print(f"📄 临时文件: {temp_file}")
            
            doc = upload_to_ragflow(kb_id, str(temp_file), client)
            
            try:
                temp_file.unlink()
                print(f"🗑️  临时文件已删除")
            except:
                pass
            
            if doc:
                print(f"✅ {keyword} 处理完成！")
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()


def main(category=None):
    """主函数"""
    print("="*60)
    print("OpenClaw 自动抓取上传器")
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
    
    try:
        searcher = NewsSearcher()
        print("✅ 搜索器初始化成功")
    except Exception as e:
        print(f"❌ 搜索器初始化失败: {e}")
        return
    
    if category:
        print(f"\n📋 开始处理单个类别: {category}")
        if category in KNOWLEDGE_BASE_IDS and category in KEYWORDS:
            process_category(category, client, searcher)
        else:
            print(f"⚠️  类别 {category} 不存在或未配置关键词")
    else:
        print("\n📋 开始处理所有类别...")
        for cat in KNOWLEDGE_BASE_IDS.keys():
            if cat not in KEYWORDS:
                continue
            process_category(cat, client, searcher)
    
    print("\n" + "="*60)
    print("✅ 所有任务处理完成！")
    print("="*60)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        main()