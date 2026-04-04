"""
News Search Module
新闻搜索模块 - 支持 Tavily 和 DuckDuckGo
"""

import logging
from typing import List, Optional, Dict, Any
from config import TAVILY_API_KEY, MAX_RESULTS_PER_KEYWORD

logger = logging.getLogger(__name__)


class NewsSearcher:
    def __init__(self, tavily_api_key: Optional[str] = None):
        self.tavily_api_key = tavily_api_key or TAVILY_API_KEY
        self.tavily_client = None

        if self.tavily_api_key:
            try:
                from tavily import TavilyClient
                self.tavily_client = TavilyClient(api_key=self.tavily_api_key)
                logger.info("Tavily 客户端初始化成功")
            except ImportError:
                logger.warning("Tavily SDK 未安装，将使用 DuckDuckGo 备选")

    def search(self, keywords: List[str], max_results: int = None) -> List[str]:
        """
        搜索关键词列表，返回去重后的URL列表
        """
        if max_results is None:
            max_results = MAX_RESULTS_PER_KEYWORD

        all_urls = []

        for keyword in keywords:
            try:
                if self.tavily_client:
                    urls = self._tavily_search(keyword, max_results)
                else:
                    urls = self._duckduckgo_search(keyword, max_results)
                all_urls.extend(urls)
                logger.info(f"关键词 '{keyword}' 搜索到 {len(urls)} 个结果")
            except Exception as e:
                logger.error(f"关键词 '{keyword}' 搜索失败: {e}")

        unique_urls = list(set(all_urls))
        logger.info(f"去重后共 {len(unique_urls)} 个URL")
        return unique_urls

    def search_with_details(self, keyword: str, max_results: int = None) -> List[Dict[str, Any]]:
        """
        搜索单个关键词，返回包含详细信息的结果列表
        """
        if max_results is None:
            max_results = MAX_RESULTS_PER_KEYWORD

        if self.tavily_client:
            return self._tavily_search_with_details(keyword, max_results)
        else:
            return self._duckduckgo_search_with_details(keyword, max_results)

    def _tavily_search(self, keyword: str, max_results: int) -> List[str]:
        """使用 Tavily API 搜索"""
        response = self.tavily_client.search(
            query=keyword,
            max_results=max_results,
            include_answer=False,
            include_raw_content=False
        )
        return [item["url"] for item in response.get("results", [])]

    def _tavily_search_with_details(self, keyword: str, max_results: int) -> List[Dict[str, Any]]:
        """使用 Tavily API 搜索并返回详细信息"""
        response = self.tavily_client.search(
            query=keyword,
            max_results=max_results,
            include_answer=False,
            include_raw_content=True
        )
        results = []
        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "raw_content": item.get("raw_content", ""),
                "published_date": item.get("published_date", "")
            })
        return results

    def _duckduckgo_search(self, keyword: str, max_results: int) -> List[str]:
        """使用 DuckDuckGo 备选搜索"""
        try:
            from duckduckgo_search import DDGS

            urls = []
            with DDGS() as ddgs:
                for r in ddgs.text(keyword, max_results=max_results):
                    urls.append(r["href"])
            return urls
        except ImportError:
            logger.error("DuckDuckGo SDK 也未安装，请安装: pip install duckduckgo-search")
            return []
        except Exception as e:
            logger.error(f"DuckDuckGo 搜索失败: {e}")
            return []

    def _duckduckgo_search_with_details(self, keyword: str, max_results: int) -> List[Dict[str, Any]]:
        """使用 DuckDuckGo 备选搜索并返回详细信息"""
        try:
            from duckduckgo_search import DDGS

            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(keyword, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "content": r.get("body", ""),
                        "raw_content": "",
                        "published_date": ""
                    })
            return results
        except ImportError:
            logger.error("DuckDuckGo SDK 也未安装，请安装: pip install duckduckgo-search")
            return []
        except Exception as e:
            logger.error(f"DuckDuckGo 搜索失败: {e}")
            return []

    def search_with_filter(self, keywords: List[str], exclude_domains: List[str] = None) -> List[str]:
        """搜索并排除指定域名"""
        urls = self.search(keywords)

        if exclude_domains:
            filtered_urls = []
            for url in urls:
                if not any(domain in url for domain in exclude_domains):
                    filtered_urls.append(url)
            return filtered_urls

        return urls
