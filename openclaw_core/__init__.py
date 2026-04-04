
"""
Openclaw Core - 基于 Claude Code 架构的增强模块

这个模块包含从 Claude Code 源码分析中借鉴的设计模式：
- 功能标志系统
- 统一工具工厂模式
- 权限系统
- 启动优化（并行预加载）
- MCP（Model Context Protocol）集成

注意：这个模块是纯新增的，不修改任何现有 Openclaw 文件
"""

__version__ = "1.0.0"
__author__ = "OpenClaw Team"

from .feature_flags import (
    FEATURE_FLAGS,
    is_feature_enabled,
    enable_feature,
    disable_feature,
    feature,
    get_feature_status,
)
from .tool_factory import (
    ToolConfig,
    ToolContext,
    Tool,
    build_skill,
)
from .permission_system import (
    PermissionManager,
    PermissionMode,
    PermissionRule,
)
from .startup_optimizer import (
    StartupOptimizer,
    PrefetchTask,
    get_optimizer,
    prefetch,
    async_prefetch,
)
from .mcp import (
    MCPServerConfig,
    MCPTool,
    MCPServerConnection,
    StdioMCPServerConnection,
    MCPClient,
    MCPServer,
)
from .tasks import (
    TaskStatus,
    TaskType,
    Task,
    TaskManager,
    LocalShellTask,
    DreamTask,
)
from .memory import (
    Memory,
    MemoryFile,
    MemoryManager,
)
from .commands import (
    CommandCategory,
    Command,
    CommandRegistry,
)
from .coordinator import (
    AgentStatus,
    TeamStatus,
    Agent,
    Team,
    Message,
    Coordinator,
)
from .plugins import (
    PluginStatus,
    PluginManifest,
    Plugin,
    PluginManager,
)
from .ui_enhanced import (
    ThemeMode,
    Theme,
    UIComponent,
    Text,
    Box,
    Button,
    Input,
    StatusBar,
    ProgressBar,
    UIManager,
    DEFAULT_THEME,
    LIGHT_THEME,
)
from .bridge import (
    BridgeMessageType,
    BridgeMessage,
    JWTManager,
    BridgePermissionCallbacks,
    BridgeMain,
    REPLBridge,
    SessionRunner,
)
from .skills_enhanced import (
    SkillType,
    SkillPromptTemplate,
    SkillMetadata,
    Skill,
    SkillRegistry,
    MCPSkillBuilder,
)
from .voice_mode import (
    VoiceState,
    VoiceTranscript,
    VoiceRecognizer,
    VoiceCommand,
    VoiceCommandManager,
    VoiceMode,
)
from .proactive_kairos import (
    ProactiveState,
    KairosMode,
    PersistentSession,
    BackgroundTask,
    ProactiveMode,
    KairosDaemon,
    CronManager,
    RemoteTriggerManager,
)

__all__ = [
    "FEATURE_FLAGS",
    "is_feature_enabled",
    "enable_feature",
    "disable_feature",
    "feature",
    "get_feature_status",
    "ToolConfig",
    "ToolContext",
    "Tool",
    "build_skill",
    "PermissionManager",
    "PermissionMode",
    "PermissionRule",
    "StartupOptimizer",
    "PrefetchTask",
    "get_optimizer",
    "prefetch",
    "async_prefetch",
    "MCPServerConfig",
    "MCPTool",
    "MCPServerConnection",
    "StdioMCPServerConnection",
    "MCPClient",
    "MCPServer",
    "TaskStatus",
    "TaskType",
    "Task",
    "TaskManager",
    "LocalShellTask",
    "DreamTask",
    "Memory",
    "MemoryFile",
    "MemoryManager",
    "CommandCategory",
    "Command",
    "CommandRegistry",
    "AgentStatus",
    "TeamStatus",
    "Agent",
    "Team",
    "Message",
    "Coordinator",
    "PluginStatus",
    "PluginManifest",
    "Plugin",
    "PluginManager",
    "ThemeMode",
    "Theme",
    "UIComponent",
    "Text",
    "Box",
    "Button",
    "Input",
    "StatusBar",
    "ProgressBar",
    "UIManager",
    "DEFAULT_THEME",
    "LIGHT_THEME",
    "BridgeMessageType",
    "BridgeMessage",
    "JWTManager",
    "BridgePermissionCallbacks",
    "BridgeMain",
    "REPLBridge",
    "SessionRunner",
    "SkillType",
    "SkillPromptTemplate",
    "SkillMetadata",
    "Skill",
    "SkillRegistry",
    "MCPSkillBuilder",
    "VoiceState",
    "VoiceTranscript",
    "VoiceRecognizer",
    "VoiceCommand",
    "VoiceCommandManager",
    "VoiceMode",
    "ProactiveState",
    "KairosMode",
    "PersistentSession",
    "BackgroundTask",
    "ProactiveMode",
    "KairosDaemon",
    "CronManager",
    "RemoteTriggerManager",
]

