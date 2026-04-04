"""
Auto Crawler Main Entry
自动抓取主程序 - 定时任务调度器
"""

import os
import sys
import time
import logging
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config import (
    KNOWLEDGE_BASE_IDS,
    KEYWORDS,
    SCHEDULE_TIMES,
    CRAWLED_URLS_FILE,
    LOG_FILE,
    RAGFLOW_BASE_URL,
    RAGFLOW_API_KEY,
    TAVILY_API_KEY
)
from searcher import NewsSearcher
from uploader import RAGFlowUploader

LOG_FILE.parent.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class UrlHistory:
    """URL历史记录管理"""

    def __init__(self, history_file: Path):
        self.history_file = history_file
        self.urls = self._load()

    def _load(self) -> set:
        if self.history_file.exists():
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return set(line.strip() for line in f if line.strip())
        return set()

    def add(self, url: str):
        self.urls.add(url)
        with open(self.history_file, 'a', encoding='utf-8') as f:
            f.write(url + '\n')

    def is_crawled(self, url: str) -> bool:
        return url in self.urls

    def filter_new(self, urls: list) -> list:
        return [url for url in urls if not self.is_crawled(url)]


class AutoCrawler:
    """自动抓取器"""

    def __init__(self):
        self.searcher = NewsSearcher()
        self.uploader = RAGFlowUploader()
        self.url_history = UrlHistory(CRAWLED_URLS_FILE)

        if not self.uploader.check_connection():
            logger.error("无法连接到 RAGFlow，请检查配置")
        else:
            logger.info("RAGFlow 连接正常")

    def crawl_category(self, category: str) -> dict:
        """
        抓取指定分类

        Args:
            category: 分类名称 (compete/industry/hotspot/social/case)

        Returns:
            抓取结果统计
        """
        kb_id = KNOWLEDGE_BASE_IDS.get(category)
        if not kb_id:
            logger.error(f"未配置分类 {category} 的知识库ID")
            return {"category": category, "status": "skipped", "reason": "KB ID not configured"}

        keywords = KEYWORDS.get(category, [])
        if not keywords:
            logger.warning(f"未配置分类 {category} 的关键词")
            return {"category": category, "status": "skipped", "reason": "No keywords"}

        logger.info(f"=" * 50)
        logger.info(f"开始抓取分类: {category}")
        logger.info(f"关键词数量: {len(keywords)}")
        logger.info(f"知识库ID: {kb_id}")
        logger.info(f"=" * 50)

        urls = self.searcher.search(keywords)
        logger.info(f"搜索到 {len(urls)} 个URL")

        new_urls = self.url_history.filter_new(urls)
        logger.info(f"其中 {len(new_urls)} 个是新URL")

        if not new_urls:
            logger.info("没有新内容需要抓取")
            return {"category": category, "status": "completed", "new_urls": 0, "uploaded": 0}

        success_count = 0
        fail_count = 0

        for url in new_urls:
            try:
                result = self.uploader.web_crawl_and_upload(kb_id, url)
                if result.get("code") == 0:
                    success_count += 1
                    self.url_history.add(url)
                else:
                    fail_count += 1
                time.sleep(1)
            except Exception as e:
                logger.error(f"上传失败 {url}: {e}")
                fail_count += 1

        logger.info(f"分类 {category} 抓取完成: 成功 {success_count}, 失败 {fail_count}")

        return {
            "category": category,
            "status": "completed",
            "total_urls": len(urls),
            "new_urls": len(new_urls),
            "uploaded": success_count,
            "failed": fail_count
        }

    def run_all(self) -> list:
        """运行所有分类的抓取任务"""
        logger.info("=" * 60)
        logger.info(f"自动抓取任务开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        results = []
        for category in KNOWLEDGE_BASE_IDS.keys():
            try:
                result = self.crawl_category(category)
                results.append(result)
            except Exception as e:
                logger.error(f"分类 {category} 执行失败: {e}")
                results.append({"category": category, "status": "error", "error": str(e)})

        logger.info("=" * 60)
        logger.info(f"自动抓取任务完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        return results


def run_once():
    """单次运行模式"""
    crawler = AutoCrawler()
    results = crawler.run_all()
    for r in results:
        print(r)


def run_schedule():
    """定时运行模式"""
    import schedule

    crawler = AutoCrawler()

    for category, time_str in SCHEDULE_TIMES.items():
        logger.info(f"设置定时任务: {category} @ {time_str}")

    def job_compete():
        crawler.crawl_category("compete")

    def job_industry():
        crawler.crawl_category("industry")

    def job_hotspot():
        crawler.crawl_category("hotspot")

    def job_social():
        crawler.crawl_category("social")

    def job_case():
        crawler.crawl_category("case")

    schedule.every().day.at("08:30").do(job_compete)
    schedule.every().day.at("09:00").do(job_case)
    schedule.every().day.at("10:00").do(job_hotspot)
    schedule.every().day.at("14:00").do(job_industry)
    schedule.every().day.at("17:00").do(job_social)

    logger.info("定时任务已配置，等待执行...")
    logger.info(f"日志文件: {LOG_FILE}")

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        run_once()
    else:
        run_schedule()
