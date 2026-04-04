"""
Auto Crawler Configuration
自动抓取配置 - 企业营销知识库

安全说明：
- API Key 优先从 macOS Keychain 读取
- 其次从环境变量读取（用于生产环境）
- 最后回退到空字符串（需要手动配置）
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from keychain_helper import SecureConfig, get_password

BASE_DIR = Path(__file__).parent

load_dotenv()

RAGFLOW_BASE_URL = os.environ.get("RAGFLOW_BASE_URL", "http://localhost")

RAGFLOW_API_KEY = (
    get_password("OpenClaw-AutoCrawler", "RAGFLOW_API_KEY") or
    os.environ.get("RAGFLOW_API_KEY", "")
)

TAVILY_API_KEY = (
    get_password("OpenClaw-AutoCrawler", "TAVILY_API_KEY") or
    os.environ.get("TAVILY_API_KEY", "")
)

def _get_kb_id(category: str) -> str:
    """从 Keychain 或环境变量获取知识库 ID"""
    key_name = f"KB_ID_{category.upper()}"
    return (
        get_password("OpenClaw-AutoCrawler", key_name) or
        os.environ.get(key_name, "")
    )

KNOWLEDGE_BASE_IDS = {
    "compete": _get_kb_id("compete"),
    "industry": _get_kb_id("industry"),
    "hotspot": _get_kb_id("hotspot"),
    "social": _get_kb_id("social"),
    "case": _get_kb_id("case"),
    "company": _get_kb_id("company"),
}

KEYWORDS = {
    "compete": [
        "五菱汽车 新车 最新发布",
        "吉利汽车 新品 上市",
        "比亚迪 新能源车 发布",
        "长城汽车 最新动态",
        "长安汽车 新动作",
        "奇瑞汽车 新车发布",
        "广汽传祺 最新消息",
        "上汽集团 新能源",
        "一汽红旗 新车上市",
        "造车新势力 理想蔚来小鹏",
    ],
    "industry": [
        "新能源汽车 行业趋势 最新",
        "汽车营销 案例 分析",
        "车企 品牌推广 策略",
        "汽车市场竞争 动态",
        "汽车行业 最新政策",
        "新能源汽车 发展趋势",
        "汽车出口 海外市场",
        "智能驾驶 行业趋势",
    ],
    "hotspot": [
        "今日热搜 汽车",
        "微博 汽车 热门话题",
        "抖音 汽车 热门视频",
        "汽车 热点事件",
        "车企 热搜 新闻",
    ],
    "social": [
        "汽车 用户评价",
        "五菱 口碑 怎么样",
        "比亚迪 车主 反馈",
        "新能源车 消费者 声音",
        "汽车 质量问题 投诉",
    ],
    "case": [
        "汽车 营销案例 成功",
        "车企 品牌推广 优秀案例",
        "汽车 活动策划 成功案例",
        "车企 路演 经典案例",
        "汽车 跨界营销 案例",
    ],
}

SCHEDULE_TIMES = {
    "compete": "08:30",
    "industry": "14:00",
    "hotspot": "10:00",
    "social": "17:00",
    "case": "09:00",
}

MAX_RESULTS_PER_KEYWORD = 5

CRAWLED_URLS_FILE = BASE_DIR / "crawled_urls.txt"

LOG_FILE = BASE_DIR / "logs" / "auto_crawler.log"

MAX_CRAWL_RETRY = 2

CRAWL_TIMEOUT = 30


def check_config() -> dict:
    """检查配置完整性"""
    issues = []

    if not RAGFLOW_API_KEY:
        issues.append("RAGFlow API Key 未配置")

    if not TAVILY_API_KEY:
        issues.append("Tavily API Key 未配置（将使用 DuckDuckGo 备选）")

    for category, kb_id in KNOWLEDGE_BASE_IDS.items():
        if not kb_id:
            issues.append(f"知识库 ID ({category}) 未配置")

    return {
        "complete": len(issues) == 0,
        "issues": issues
    }
