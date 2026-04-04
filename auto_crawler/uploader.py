"""
RAGFlow Uploader Module
RAGFlow 上传模块 - 将网页内容抓取并上传到知识库
"""

import logging
import requests
from datetime import datetime
from typing import Optional, Dict, List
from config import (
    RAGFLOW_BASE_URL,
    RAGFLOW_API_KEY,
    KNOWLEDGE_BASE_IDS,
    MAX_CRAWL_RETRY,
    CRAWL_TIMEOUT
)

logger = logging.getLogger(__name__)


class RAGFlowUploader:
    def __init__(self, base_url: str = None, api_key: str = None):
        self.base_url = base_url or RAGFLOW_BASE_URL
        self.api_key = api_key or RAGFLOW_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def web_crawl_and_upload(self, kb_id: str, url: str, name: str = None) -> Dict:
        """
        抓取网页内容并上传到指定知识库

        Args:
            kb_id: 知识库ID
            url: 网页URL
            name: 自定义名称（可选）

        Returns:
            API响应字典
        """
        if not name:
            name = f"auto-crawl-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        payload = {
            "kb_id": kb_id,
            "url": url,
            "name": name
        }

        for attempt in range(MAX_CRAWL_RETRY):
            try:
                response = requests.post(
                    f"{self.base_url}/v1/document/web_crawl",
                    headers=self.headers,
                    json=payload,
                    timeout=CRAWL_TIMEOUT
                )

                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        logger.info(f"成功上传: {url}")
                        return result
                    else:
                        logger.warning(f"上传返回错误: {result.get('message', 'Unknown error')}")
                        return result
                else:
                    logger.warning(f"HTTP {response.status_code}: {response.text}")

            except requests.exceptions.Timeout:
                logger.warning(f"超时 (尝试 {attempt + 1}/{MAX_CRAWL_RETRY}): {url}")
            except requests.exceptions.RequestException as e:
                logger.error(f"请求失败 (尝试 {attempt + 1}/{MAX_CRAWL_RETRY}): {e}")

        return {"code": -1, "message": f"Failed after {MAX_CRAWL_RETRY} attempts"}

    def upload_batch(self, kb_id: str, urls: List[str]) -> Dict:
        """
        批量上传URL到知识库

        Args:
            kb_id: 知识库ID
            urls: URL列表

        Returns:
            上传结果统计
        """
        success_count = 0
        fail_count = 0
        failed_urls = []

        for url in urls:
            result = self.web_crawl_and_upload(kb_id, url)
            if result.get("code") == 0:
                success_count += 1
            else:
                fail_count += 1
                failed_urls.append(url)

        return {
            "total": len(urls),
            "success": success_count,
            "fail": fail_count,
            "failed_urls": failed_urls
        }

    def get_knowledgebases(self) -> List[Dict]:
        """获取所有知识库列表"""
        try:
            response = requests.get(
                f"{self.base_url}/v1/knowledgebases",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get("data", [])
            return []
        except Exception as e:
            logger.error(f"获取知识库列表失败: {e}")
            return []

    def get_kb_info(self, kb_id: str) -> Optional[Dict]:
        """获取指定知识库信息"""
        try:
            response = requests.get(
                f"{self.base_url}/v1/knowledgebases/{kb_id}",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get("data")
            return None
        except Exception as e:
            logger.error(f"获取知识库信息失败: {e}")
            return None

    def check_connection(self) -> bool:
        """检查RAGFlow连接"""
        try:
            response = requests.get(
                f"{self.base_url}/v1/knowledgebases",
                headers=self.headers,
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
