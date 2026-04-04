
"""
插件系统 - 可扩展性和第三方插件支持

基于 Claude Code 的 Plugin 系统，参考：claude-code/src/types/plugin.ts

功能：
- 插件加载器
- 插件 API 表面
- 内置插件
- 插件管理
"""

import importlib
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum


class PluginStatus(Enum):
    """插件状态"""
    DISABLED = "disabled"
    ENABLED = "enabled"
    ERROR = "error"


@dataclass
class PluginManifest:
    """插件清单"""
    name: str
    version: str
    description: str
    author: Optional[str] = None
    homepage: Optional[str] = None
    license: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)


@dataclass
class Plugin:
    """插件"""
    id: str
    manifest: PluginManifest
    status: PluginStatus = PluginStatus.DISABLED
    module: Any = None
    path: Optional[Path] = None
    loaded_at: Optional[Any] = None
    error: Optional[str] = None


class PluginManager:
    """
    插件管理器

    基于 Claude Code 的 Plugin 系统设计
    """

    def __init__(self, plugin_dirs: List[Path] = None):
        self.plugin_dirs = plugin_dirs or []
        self.plugins: Dict[str, Plugin] = {}
        self._builtin_plugins: Dict[str, Plugin] = {}
        self._load_builtin_plugins()

    def _load_builtin_plugins(self):
        """加载内置插件"""
        builtin_plugins = [
            {
                "name": "memory-lancedb",
                "version": "0.1.0",
                "description": "Long-term memory using LanceDB",
                "tags": ["memory", "database"]
            },
            {
                "name": "lossless-claw",
                "version": "0.1.0",
                "description": "Lossless context management",
                "tags": ["context", "memory"]
            },
            {
                "name": "ragflow-api",
                "version": "0.1.0",
                "description": "RAGFlow API integration",
                "tags": ["rag", "knowledge"]
            },
        ]

        for plugin_info in builtin_plugins:
            plugin_id = f"builtin.{plugin_info['name']}"
            manifest = PluginManifest(
                name=plugin_info["name"],
                version=plugin_info["version"],
                description=plugin_info["description"],
                tags=plugin_info.get("tags", [])
            )
            plugin = Plugin(
                id=plugin_id,
                manifest=manifest,
                status=PluginStatus.ENABLED
            )
            self._builtin_plugins[plugin_id] = plugin
            self.plugins[plugin_id] = plugin

    def discover_plugins(self) -&gt; List[Plugin]:
        """
        发现插件

        Returns:
            List[Plugin]: 发现的插件列表
        """
        discovered = []

        for plugin_dir in self.plugin_dirs:
            if not plugin_dir.exists():
                continue

            for item in plugin_dir.iterdir():
                if item.is_dir():
                    manifest_path = item / "plugin.json"
                    if manifest_path.exists():
                        try:
                            from datetime import datetime
                            import json
                            with open(manifest_path) as f:
                                manifest_data = json.load(f)
                            manifest = PluginManifest(
                                name=manifest_data["name"],
                                version=manifest_data["version"],
                                description=manifest_data.get("description", ""),
                                author=manifest_data.get("author"),
                                homepage=manifest_data.get("homepage"),
                                license=manifest_data.get("license"),
                                tags=manifest_data.get("tags", []),
                                dependencies=manifest_data.get("dependencies", [])
                            )
                            plugin_id = f"external.{manifest.name}"
                            plugin = Plugin(
                                id=plugin_id,
                                manifest=manifest,
                                path=item,
                                loaded_at=datetime.now()
                            )
                            discovered.append(plugin)
                            self.plugins[plugin_id] = plugin
                        except Exception as e:
                            print(f"Error loading plugin from {item}: {e}")

        return discovered

    def get_plugin(self, plugin_id: str) -&gt; Optional[Plugin]:
        """获取插件"""
        return self.plugins.get(plugin_id)

    def list_plugins(
        self,
        status: Optional[PluginStatus] = None,
        include_builtin: bool = True
    ) -&gt; List[Plugin]:
        """
        列出插件

        Args:
            status: 按状态过滤
            include_builtin: 是否包含内置插件

        Returns:
            List[Plugin]: 插件列表
        """
        plugins = list(self.plugins.values())

        if not include_builtin:
            plugins = [p for p in plugins if not p.id.startswith("builtin.")]

        if status:
            plugins = [p for p in plugins if p.status == status]

        return sorted(plugins, key=lambda p: p.id)

    def load_plugin(self, plugin_id: str) -&gt; bool:
        """
        加载插件

        Args:
            plugin_id: 插件 ID

        Returns:
            bool: 是否成功加载
        """
        plugin = self.get_plugin(plugin_id)
        if not plugin:
            return False

        if plugin.status == PluginStatus.ENABLED:
            return True

        try:
            if plugin.path:
                module_name = f"openclaw_plugins.{plugin.manifest.name}"
                spec = importlib.util.spec_from_file_location(
                    module_name,
                    plugin.path / "__init__.py"
                )
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    spec.loader.exec_module(module)
                    plugin.module = module

            plugin.status = PluginStatus.ENABLED
            from datetime import datetime
            plugin.loaded_at = datetime.now()
            return True
        except Exception as e:
            plugin.status = PluginStatus.ERROR
            plugin.error = str(e)
            return False

    def unload_plugin(self, plugin_id: str) -&gt; bool:
        """
        卸载插件

        Args:
            plugin_id: 插件 ID

        Returns:
            bool: 是否成功卸载
        """
        plugin = self.get_plugin(plugin_id)
        if not plugin:
            return False

        if plugin.id.startswith("builtin."):
            plugin.status = PluginStatus.DISABLED
            plugin.module = None
            return True

        plugin.status = PluginStatus.DISABLED
        plugin.module = None
        plugin.error = None
        return True

    def enable_plugin(self, plugin_id: str) -&gt; bool:
        """启用插件"""
        return self.load_plugin(plugin_id)

    def disable_plugin(self, plugin_id: str) -&gt; bool:
        """禁用插件"""
        return self.unload_plugin(plugin_id)

    def reload_plugins(self):
        """重新加载所有插件"""
        for plugin_id in list(self.plugins.keys()):
            if not plugin_id.startswith("builtin."):
                del self.plugins[plugin_id]

        self.discover_plugins()

        for plugin in self.plugins.values():
            if plugin.status == PluginStatus.ENABLED:
                self.load_plugin(plugin.id)

    def get_plugin_api(self, plugin_id: str) -&gt; Optional[Dict[str, Any]]:
        """
        获取插件 API

        Args:
            plugin_id: 插件 ID

        Returns:
            Optional[Dict[str, Any]]: 插件 API
        """
        plugin = self.get_plugin(plugin_id)
        if not plugin or not plugin.module:
            return None

        if hasattr(plugin.module, "get_plugin_api"):
            return plugin.module.get_plugin_api()

        return None

__all__ = [
    "PluginStatus",
    "PluginManifest",
    "Plugin",
    "PluginManager",
]

