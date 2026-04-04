#!/usr/bin/env python3
"""
定时任务调度器
使用 schedule 库实现定时抓取
"""

import time
import logging
from datetime import datetime
from pathlib import Path

from config import SCHEDULE_TIMES, LOG_FILE
import schedule

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def run_task(category):
    """运行单个类别的任务"""
    logger.info(f"开始执行任务: {category}")
    
    try:
        from auto_uploader import main as run_uploader
        run_uploader(category)
        logger.info(f"任务完成: {category}")
    except Exception as e:
        logger.error(f"任务执行失败: {category}, 错误: {e}")
        import traceback
        logger.error(traceback.format_exc())


def setup_schedule():
    """设置定时任务"""
    logger.info("="*60)
    logger.info("设置定时任务")
    logger.info("="*60)
    
    for category, time_str in SCHEDULE_TIMES.items():
        logger.info(f"  - {category}: 每天 {time_str}")
        schedule.every().day.at(time_str).do(run_task, category)
    
    logger.info("="*60)


def main():
    """主函数 - 运行调度器"""
    setup_schedule()
    
    logger.info("\n⏰ 定时任务调度器已启动")
    logger.info(f"📝 下次任务时间:")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("\n👋 调度器已停止")


if __name__ == "__main__":
    main()
