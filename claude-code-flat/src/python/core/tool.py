
"""
工具系统 - 统一的工具工厂模式
"""

from dataclasses import dataclass
from typing import Dict, Any, Callable, Optional, Type
from pydantic import BaseModel, ValidationError


@dataclass
class ToolContext:
    """工具执行上下文"""
    cwd: str
    permission_manager: Optional[Any] = None
    session_id: Optional[str] = None


class Tool:
    """工具基类"""

    name: str
    description: str
    input_schema: Type[BaseModel]

    def __init__(self):
        pass

    async def execute(self, args: Dict[str, Any], context: ToolContext) -&gt; Any:
        """执行工具（子类实现）"""
        raise NotImplementedError

    async def check_permissions(self, args: Dict[str, Any], context: ToolContext) -&gt; bool:
        """检查权限（可选）"""
        if context.permission_manager:
            return context.permission_manager.check_permission(
                self.name, args
            )
        return True


@dataclass
class ToolConfig:
    """工具配置"""
    name: str
    description: str
    input_schema: Type[BaseModel]
    execute: Callable[[Dict[str, Any], ToolContext], Any]
    check_permissions: Optional[Callable[[Dict[str, Any], ToolContext], bool]] = None


def build_tool(config: ToolConfig):
    """
    工具工厂

    示例:
        class MyInput(BaseModel):
            query: str

        @build_tool(ToolConfig(
            name="my_tool",
            description="My tool description",
            input_schema=MyInput,
            execute=my_execute_func
        ))
        class MyTool:
            pass
    """
    def decorator(cls):
        class WrappedTool(Tool):
            name = config.name
            description = config.description
            input_schema = config.input_schema

            async def execute(self, args: Dict[str, Any], context: ToolContext) -&gt; Any:
                try:
                    validated = config.input_schema(**args)
                except ValidationError as e:
                    raise ValueError(f"Invalid input: {e}")

                return await config.execute(validated.model_dump(), context)

            async def check_permissions(self, args: Dict[str, Any], context: ToolContext) -&gt; bool:
                if config.check_permissions:
                    return await config.check_permissions(args, context)
                return await super().check_permissions(args, context)

        WrappedTool.__name__ = f"{config.name}Tool"
        return WrappedTool

    return decorator

