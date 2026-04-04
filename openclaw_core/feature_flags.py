
"""
功能标志系统 - 灵活开关 Openclaw 的各个功能

基于 Claude Code 的 Feature Flags 设计
"""

import os
from functools import wraps

# 功能标志配置 - 可以通过环境变量覆盖
FEATURE_FLAGS = {
    "RAGFLOW": os.getenv("OPENCLAW_RAGFLOW", "true").lower() == "true",
    "ASTRBOT": os.getenv("OPENCLAW_ASTRBOT", "true").lower() == "true",
    "CLAWTEAM": os.getenv("OPENCLAW_CLAWTEAM", "true").lower() == "true",
    "STAR_OFFICE_UI": os.getenv("OPENCLAW_STAR_OFFICE_UI", "true").lower() == "true",
    "LOSSLESS_CONTEXT": os.getenv("OPENCLAW_LOSSLESS_CONTEXT", "true").lower() == "true",
    "MEMORY_LANCEDB": os.getenv("OPENCLAW_MEMORY_LANCEDB", "true").lower() == "true",
    "AUTO_CRAWLER": os.getenv("OPENCLAW_AUTO_CRAWLER", "true").lower() == "true",
}


def feature(flag_name):
    """
    功能标志装饰器

    示例:
        from openclaw_core import feature

        @feature("RAGFLOW")
        def query_knowledge_base(query):
            # 只有 RAGFLOW 开启时才执行
            pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not FEATURE_FLAGS.get(flag_name, False):
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator


def is_feature_enabled(flag_name):
    """
    检查功能是否启用

    示例:
        if is_feature_enabled("RAGFLOW"):
            init_ragflow()
    """
    return FEATURE_FLAGS.get(flag_name, False)


def enable_feature(flag_name):
    """
    启用功能

    示例:
        enable_feature("STAR_OFFICE_UI")
    """
    FEATURE_FLAGS[flag_name] = True


def disable_feature(flag_name):
    """
    禁用功能

    示例:
        disable_feature("AUTO_CRAWLER")
    """
    FEATURE_FLAGS[flag_name] = False


def get_feature_status():
    """
    获取所有功能标志状态

    示例:
        status = get_feature_status()
        for flag, enabled in status.items():
            print(f"{flag}: {'✅' if enabled else '❌'}")
    """
    return FEATURE_FLAGS.copy()

