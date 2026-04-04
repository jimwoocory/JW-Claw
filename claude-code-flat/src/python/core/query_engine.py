
"""
QueryEngine - 核心 LLM 引擎
"""

import asyncio
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from .tool import Tool, ToolContext
from .permission import PermissionManager


class MessageRole(Enum):
    """消息角色"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


@dataclass
class Message:
    """消息"""
    role: MessageRole
    content: str
    tool_calls: List[Dict] = field(default_factory=list)
    tool_results: List[Dict] = field(default_factory=list)


@dataclass
class QueryEngineConfig:
    """QueryEngine 配置"""
    model: str = "claude-3-sonnet-20240229"
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    max_turns: int = 20
    max_tokens: Optional[int] = None
    temperature: float = 0.7
    system_prompt: Optional[str] = None


class QueryEngine:
    """
    核心查询引擎

    负责管理对话生命周期、调用 LLM API、执行工具
    """

    def __init__(self, config: QueryEngineConfig):
        self.config = config
        self.messages: List[Message] = []
        self.tools: Dict[str, Tool] = {}
        self.permission_manager = PermissionManager()
        self._tool_context: Optional[ToolContext] = None

    def register_tool(self, tool: Tool):
        """注册工具"""
        self.tools[tool.name] = tool

    def register_tools(self, tools: List[Tool]):
        """批量注册工具"""
        for tool in tools:
            self.register_tool(tool)

    def set_context(self, cwd: str, session_id: Optional[str] = None):
        """设置执行上下文"""
        self._tool_context = ToolContext(
            cwd=cwd,
            permission_manager=self.permission_manager,
            session_id=session_id
        )

    async def query(self, user_input: str) -&gt; str:
        """
        执行查询

        Args:
            user_input: 用户输入

        Returns:
            str: 最终响应
        """
        if not self._tool_context:
            raise ValueError("请先调用 set_context() 设置执行上下文")

        self.messages.append(Message(
            role=MessageRole.USER,
            content=user_input
        ))

        turn = 0
        while turn &lt; self.config.max_turns:
            turn += 1

            llm_response = await self._call_llm()

            if not llm_response.tool_calls:
                self.messages.append(Message(
                    role=MessageRole.ASSISTANT,
                    content=llm_response.content
                ))
                return llm_response.content

            self.messages.append(Message(
                role=MessageRole.ASSISTANT,
                content=llm_response.content,
                tool_calls=llm_response.tool_calls
            ))

            for tool_call in llm_response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call.get("arguments", {})

                if tool_name not in self.tools:
                    result = f"Error: Tool '{tool_name}' not found"
                else:
                    tool = self.tools[tool_name]
                    allowed = await tool.check_permissions(tool_args, self._tool_context)

                    if not allowed:
                        result = f"Permission denied for tool '{tool_name}'"
                    else:
                        try:
                            result = await tool.execute(tool_args, self._tool_context)
                        except Exception as e:
                            result = f"Error executing tool '{tool_name}': {str(e)}"

                self.messages.append(Message(
                    role=MessageRole.TOOL,
                    content=str(result),
                    tool_results=[{"tool_call": tool_call, "result": result}]
                ))

        return "Maximum turns reached"

    async def _call_llm(self) -&gt; Any:
        """
        调用 LLM API（占位实现）

        实际项目中应该使用 Anthropic/OpenAI SDK
        """
        class DummyResponse:
            content = "This is a dummy response. Connect to real LLM API."
            tool_calls = []

        await asyncio.sleep(0.1)
        return DummyResponse()

