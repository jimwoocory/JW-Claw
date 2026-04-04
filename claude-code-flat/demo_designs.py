
"""
Claude Code Flat - 设计演示（独立版本）
直接在脚本中实现核心设计概念
"""

import os
import fnmatch
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Callable, Optional, List
from functools import wraps

print("=" * 70)
print("🦞 Claude Code Flat - 设计体验")
print("=" * 70)
print()

# =============================================================================
# 1. 功能标志系统 (Feature Flags)
# =============================================================================
print("【1/3】功能标志系统")
print("-" * 70)

FEATURE_FLAGS = {
    "TOOLS": os.getenv("CC_FLAT_TOOLS", "true").lower() == "true",
    "COMMANDS": os.getenv("CC_FLAT_COMMANDS", "true").lower() == "true",
    "MCP": os.getenv("CC_FLAT_MCP", "false").lower() == "true",
    "PERMISSIONS": os.getenv("CC_FLAT_PERMISSIONS", "true").lower() == "true",
    "MEMORY": os.getenv("CC_FLAT_MEMORY", "false").lower() == "true",
    "COORDINATOR": os.getenv("CC_FLAT_COORDINATOR", "false").lower() == "true",
    "VOICE": os.getenv("CC_FLAT_VOICE", "false").lower() == "true",
}

def feature(flag_name):
    """功能标志装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not FEATURE_FLAGS.get(flag_name, False):
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator

def is_feature_enabled(flag_name):
    return FEATURE_FLAGS.get(flag_name, False)

def enable_feature(flag_name):
    FEATURE_FLAGS[flag_name] = True

def disable_feature(flag_name):
    FEATURE_FLAGS[flag_name] = False

print("当前功能标志状态：")
for flag, enabled in FEATURE_FLAGS.items():
    status = "✅" if enabled else "❌"
    print(f"  {status} {flag}")

print("\n禁用 TOOLS...")
disable_feature("TOOLS")
print(f"TOOLS 现在: {'✅' if is_feature_enabled('TOOLS') else '❌'}")

print("\n重新启用 TOOLS...")
enable_feature("TOOLS")
print(f"TOOLS 现在: {'✅' if is_feature_enabled('TOOLS') else '❌'}")
print("\n✅ 功能标志系统演示完成！")
print("💡 这个设计可以让企业客户灵活选择需要的功能")

print("\n" + "=" * 70 + "\n")

# =============================================================================
# 2. 权限系统 (Permission System)
# =============================================================================
print("【2/3】权限系统")
print("-" * 70)

class PermissionMode(Enum):
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"

@dataclass
class PermissionRule:
    pattern: str
    allow: bool

class PermissionManager:
    def __init__(self):
        self.mode = PermissionMode.DEFAULT
        self.rules = []

    def add_rule(self, pattern, allow):
        self.rules.append(PermissionRule(pattern, allow))

    def check_permission(self, tool_name, args, prompt_user=None):
        args_str = ", ".join([f"{k}={v}" for k, v in args.items()])
        invocation_str = f"{tool_name}({args_str})"

        for rule in self.rules:
            if fnmatch.fnmatch(invocation_str, rule.pattern):
                return rule.allow

        if self.mode == PermissionMode.BYPASS:
            return True
        elif self.mode == PermissionMode.DEFAULT:
            if prompt_user:
                return prompt_user(tool_name, args)
            return False
        elif self.mode == PermissionMode.PLAN:
            if prompt_user:
                return prompt_user(tool_name, args, plan_mode=True)
            return False
        elif self.mode == PermissionMode.AUTO:
            safe_tools = ["FileRead", "Glob", "Grep", "WebFetch", "ListMcpResources"]
            if tool_name in safe_tools:
                return True
            return False

        return False

perms = PermissionManager()
print("1️⃣  DEFAULT 模式（每个操作都询问）")
perms.mode = PermissionMode.DEFAULT
print(f"   模式: {perms.mode.value}")

print("\n2️⃣  添加权限规则")
perms.add_rule("FileRead(*)", allow=True)
perms.add_rule("Bash(git *)", allow=True)
perms.add_rule("Bash(rm -rf *)", allow=False)
print("   添加规则:")
print("   - FileRead(*) - 允许")
print("   - Bash(git *) - 允许")
print("   - Bash(rm -rf *) - 拒绝")

print("\n3️⃣  检查权限")
test_cases = [
    ("FileRead", {"path": "test.txt"}),
    ("Bash", {"command": "git status"}),
    ("Bash", {"command": "rm -rf /"}),
    ("Bash", {"command": "npm install"}),
]

for tool_name, args in test_cases:
    allowed = perms.check_permission(tool_name, args)
    status = "✅ 允许" if allowed else "❌ 拒绝"
    print(f"   {tool_name}({args}): {status}")

print("\n4️⃣  BYPASS 模式（全部允许）")
perms.mode = PermissionMode.BYPASS
for tool_name, args in test_cases:
    allowed = perms.check_permission(tool_name, args)
    status = "✅ 允许" if allowed else "❌ 拒绝"
    print(f"   {tool_name}({args}): {status}")

print("\n✅ 权限系统演示完成！")
print("💡 4 种模式：DEFAULT、PLAN、BYPASS、AUTO")

print("\n" + "=" * 70 + "\n")

# =============================================================================
# 3. 工具系统 (Tool System)
# =============================================================================
print("【3/3】工具系统")
print("-" * 70)

@dataclass
class ToolContext:
    cwd: str
    permission_manager: Optional[Any] = None
    session_id: Optional[str] = None

class Tool:
    name: str
    description: str

    def __init__(self):
        pass

    async def execute(self, args, context):
        raise NotImplementedError

    async def check_permissions(self, args, context):
        if context.permission_manager:
            return context.permission_manager.check_permission(
                self.name, args
            )
        return True

@dataclass
class ToolConfig:
    name: str
    description: str
    input_schema: Any
    execute: Callable
    check_permissions: Optional[Callable] = None

def build_tool(config):
    def decorator(cls):
        class WrappedTool(Tool):
            name = config.name
            description = config.description
            input_schema = config.input_schema

            async def execute(self, args, context):
                try:
                    validated = config.input_schema(**args)
                except Exception as e:
                    raise ValueError(f"Invalid input: {e}")
                return await config.execute(validated.model_dump(), context)

            async def check_permissions(self, args, context):
                if config.check_permissions:
                    return await config.check_permissions(args, context)
                return await super().check_permissions(args, context)

        WrappedTool.__name__ = f"{config.name}Tool"
        return WrappedTool
    return decorator

print("✅ 工具基类和工厂导入成功")

# 简单的 Pydantic 替代方案
class BaseModel:
    def __init__(self, **kwargs):
        self._data = kwargs
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def model_dump(self):
        return self._data

class HelloInput(BaseModel):
    def __init__(self, name):
        super().__init__(name=name)
        self.name = name

import asyncio

async def hello_execute(args, context):
    return f"Hello, {args['name']}! from {context.cwd}"

@build_tool(ToolConfig(
    name="Hello",
    description="Say hello",
    input_schema=HelloInput,
    execute=hello_execute
))
class HelloTool:
    pass

print("✅ 工具工厂演示完成")

# 简化工具执行演示，直接测试
class SimpleTool:
    name = "HelloSimple"
    description = "Simple hello tool"
    
    async def execute(self, args, context):
        return f"Hello, {args['name']}! from {context.cwd}"

context = ToolContext(cwd="/Users/dianchi/Openclaw/claude-code-flat")

result = asyncio.run(SimpleTool().execute({"name": "OpenClaw"}, context))
print(f"\n✅ 工具执行结果: {result}")

print("\n✅ 工具系统演示完成！")
print("💡 所有工具都使用统一的 build_tool 工厂模式")

print("\n" + "=" * 70)
print("🎉 所有设计体验完成！")
print("=" * 70)
print()
print("📋 设计总结:")
print("  1. 功能标志系统 - 灵活开关功能")
print("  2. 权限系统 - 4种模式+规则匹配")
print("  3. 工具系统 - 工厂模式统一管理")

