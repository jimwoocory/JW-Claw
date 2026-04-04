
"""
功能标志系统 - 灵活开关特性
"""

import os
from functools import wraps
from typing import Callable, Any

FEATURE_FLAGS = {
    "TOOLS": os.getenv("CC_FLAT_TOOLS", "true").lower() == "true",
    "COMMANDS": os.getenv("CC_FLAT_COMMANDS", "true").lower() == "true",
    "MCP": os.getenv("CC_FLAT_MCP", "false").lower() == "true",
    "PERMISSIONS": os.getenv("CC_FLAT_PERMISSIONS", "true").lower() == "true",
    "MEMORY": os.getenv("CC_FLAT_MEMORY", "false").lower() == "true",
    "COORDINATOR": os.getenv("CC_FLAT_COORDINATOR", "false").lower() == "true",
    "VOICE": os.getenv("CC_FLAT_VOICE", "false").lower() == "true",
}


def feature(flag_name: str):
    """
    功能标志装饰器

    示例:
        @feature("MCP")
        def my_function():
            pass
    """
    def decorator(func: Callable) -&gt; Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -&gt; Any:
            if not FEATURE_FLAGS.get(flag_name, False):
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator


def is_feature_enabled(flag_name: str) -&gt; bool:
    """检查功能是否启用"""
    return FEATURE_FLAGS.get(flag_name, False)


def enable_feature(flag_name: str):
    """启用功能"""
    FEATURE_FLAGS[flag_name] = True


def disable_feature(flag_name: str):
    """禁用功能"""
    FEATURE_FLAGS[flag_name] = False

