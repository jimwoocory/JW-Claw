from __future__ import annotations

import logging
from .base import BaseTool, SimpleTool

logger = logging.getLogger("jw_claw.tools")


class ToolRegistry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._tools: dict[str, BaseTool] = {}
            cls._instance._aliases: dict[str, str] = {}
        return cls._instance

    def register(self, tool: BaseTool, aliases: list[str] | None = None):
        name = tool.name or tool.__class__.__name__
        self._tools[name] = tool
        logger.info(f"工具注册: {name} (domain={tool.domain})")
        if aliases:
            for alias in aliases:
                self._aliases[alias] = name

    def unregister(self, name: str):
        if name in self._tools:
            del self._tools[name]
            self._aliases = {k: v for k, v in self._aliases.items() if v != name}

    def get(self, name: str) -> BaseTool | None:
        resolved = self._aliases.get(name, name)
        return self._tools.get(resolved)

    async def execute(self, name: str, **kwargs):
        tool = self.get(name)
        if not tool:
            raise ValueError(f"未找到工具: {name}")
        valid, msg = tool.validate_params(kwargs)
        if not valid:
            from .base import ToolResult
            return ToolResult.fail(f"参数验证失败: {msg}")
        return await tool.execute(**kwargs)

    def list_tools(self, domain: str | None = None) -> list[dict]:
        tools = []
        for tool in self._tools.values():
            if domain is None or tool.domain == domain:
                tools.append(tool.get_info().to_dict())
        tools.sort(key=lambda t: (t["domain"], t["name"]))
        return tools

    def list_by_domain(self) -> dict[str, list[dict]]:
        result: dict[str, list[dict]] = {}
        for tool in self._tools.values():
            d = tool.domain or "general"
            if d not in result:
                result[d] = []
            result[d].append(tool.get_info().to_dict())
        for d in result:
            result[d].sort(key=lambda t: t["name"])
        return result

    def count(self) -> int:
        return len(self._tools)

    def count_by_domain(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for tool in self._tools.values():
            d = tool.domain or "general"
            counts[d] = counts.get(d, 0) + 1
        return counts

    def has_tool(self, name: str) -> bool:
        resolved = self._aliases.get(name, name)
        return resolved in self._tools

    def get_names(self) -> list[str]:
        return list(self._tools.keys())

    def clear(self):
        self._tools.clear()
        self._aliases.clear()


GlobalToolRegistry = ToolRegistry()


def register_builtin_tools():
    registry = GlobalToolRegistry

    async def web_search_handler(query, sources=None, **kw):
        src = ", ".join(sources) if sources else "默认"
        return f"[搜索结果] 查询: {query} | 来源: {src}\n→ 结果摘要...\n(接入真实搜索 API 后返回实际数据)"

    async def llm_handler(prompt, template=None, **kw):
        tmpl = template or "default"
        return f"[LLM 输出] 模板: {tmpl} | 输入: {(prompt or '')[:80]}..."

    async def analysis_handler(data_ref=None, **kw):
        return f"[分析结果] 输入数据: {str(data_ref)[:100] if data_ref else '无'}\n→ 分析维度: 趋势/指标/洞察/建议"

    async def opencli_handler(command, timeout=30, **kw):
        try:
            import subprocess
            proc = subprocess.run(["opencli"] + command.split(),
                                  capture_output=True, text=True, timeout=timeout)
            if proc.returncode == 0:
                return proc.stdout.strip()
            return f"OpenCLI 错误: {proc.stderr.strip()}"
        except FileNotFoundError:
            return "OpenCLI 未安装。请运行: npm install -g @jackwener/opencli"
        except Exception as e:
            return f"OpenCLI 执行错误: {e}"

    registry.register(SimpleTool("web_search", web_search_handler,
                                 description="网络搜索工具，支持多数据源",
                                 domain="marketing"))
    registry.register(SimpleTool("llm", llm_handler,
                                 description="LLM 大模型推理工具",
                                 domain="general"), aliases=["model", "ai"])
    registry.register(SimpleTool("analysis", analysis_handler,
                                 description="数据分析与洞察工具",
                                 domain="marketing"))
    registry.register(SimpleTool("opencli", opencli_handler,
                                 description="OpenCLI CLI 工具集成",
                                 domain="marketing"))

    logger.info(f"内置工具注册完成 ({registry.count()} 个)")
