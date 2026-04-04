
"""
统一工具工厂模式 - 标准化 Openclaw 的 Skills 开发

基于 Claude Code 的 build_tool 设计
"""

from functools import wraps


class ToolContext:
    """
    工具执行上下文

    包含执行工具所需的所有上下文信息
    """
    def __init__(self, cwd, session_id=None, user_id=None, extra=None):
        self.cwd = cwd
        self.session_id = session_id
        self.user_id = user_id
        self.extra = extra


class Tool:
    """
    工具基类

    所有技能/工具都应该继承这个基类
    """
    name = ""
    description = ""
    input_schema = None

    def __init__(self):
        pass

    async def execute(self, args, context):
        """
        执行工具（子类必须实现）

        Args:
            args: 验证后的参数
            context: 执行上下文

        Returns:
            执行结果
        """
        raise NotImplementedError

    async def check_permissions(self, args, context):
        """
        检查权限（可选，子类可以覆盖）

        Args:
            args: 工具参数
            context: 执行上下文

        Returns:
            bool: 是否允许执行
        """
        return True


class ToolConfig:
    """
    工具配置

    用于 build_skill 装饰器
    """
    def __init__(self, name, description, input_schema, execute, check_permissions=None):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.execute = execute
        self.check_permissions = check_permissions


def build_skill(config):
    """
    统一的 Skill 工厂装饰器

    基于 Claude Code 的 build_tool 设计

    示例:
        from openclaw_core import ToolConfig, ToolContext, build_skill

        class DataAnalyticsInput:
            def __init__(self, query, data_source="default"):
                self.query = query
                self.data_source = data_source

        async def execute_data_analytics(args, context):
            # 执行逻辑
            return {"result": "..."}

        @build_skill(ToolConfig(
            name="data-analytics",
            description="数据分析技能",
            input_schema=DataAnalyticsInput,
            execute=execute_data_analytics,
        ))
        class DataAnalyticsSkill:
            pass
    """
    def decorator(cls):
        class WrappedTool(Tool):
            name = config.name
            description = config.description
            input_schema = config.input_schema

            async def execute(self, args, context):
                try:
                    if config.input_schema:
                        validated = config.input_schema(**args)
                    else:
                        validated = args
                except Exception as e:
                    raise ValueError(f"Invalid input: {e}")

                if config.input_schema:
                    return await config.execute(vars(validated), context)
                else:
                    return await config.execute(args, context)

            async def check_permissions(self, args, context):
                if config.check_permissions:
                    return await config.check_permissions(args, context)
                return await super().check_permissions(args, context)

        WrappedTool.__name__ = f"{config.name}Skill"
        return WrappedTool

    return decorator

