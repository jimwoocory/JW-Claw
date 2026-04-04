
"""
核心模块 - QueryEngine、工具、权限等
"""

from .query_engine import QueryEngine, QueryEngineConfig, Message, MessageRole
from .tool import Tool, ToolContext, build_tool, ToolConfig
from .permission import PermissionManager, PermissionMode, PermissionRule
from .feature_flags import feature, FEATURE_FLAGS, is_feature_enabled

__all__ = [
    "QueryEngine",
    "QueryEngineConfig",
    "Message",
    "MessageRole",
    "Tool",
    "ToolContext",
    "build_tool",
    "ToolConfig",
    "PermissionManager",
    "PermissionMode",
    "PermissionRule",
    "feature",
    "FEATURE_FLAGS",
    "is_feature_enabled",
]

