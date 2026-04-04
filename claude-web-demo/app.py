
"""
Claude Code Web Demo - 网页版体验
直接在文件中实现核心功能以避免兼容性问题
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
import fnmatch
from enum import Enum
from dataclasses import dataclass
from functools import wraps
from pathlib import Path

app = Flask(__name__)
CORS(app)

# =============================================================================
# 1. 功能标志系统
# =============================================================================
FEATURE_FLAGS = {
    "TOOLS": os.getenv("CC_FLAT_TOOLS", "true").lower() == "true",
    "COMMANDS": os.getenv("CC_FLAT_COMMANDS", "true").lower() == "true",
    "MCP": os.getenv("CC_FLAT_MCP", "false").lower() == "true",
    "PERMISSIONS": os.getenv("CC_FLAT_PERMISSIONS", "true").lower() == "true",
    "MEMORY": os.getenv("CC_FLAT_MEMORY", "false").lower() == "true",
    "COORDINATOR": os.getenv("CC_FLAT_COORDINATOR", "false").lower() == "true",
    "VOICE": os.getenv("CC_FLAT_VOICE", "false").lower() == "true",
}

def is_feature_enabled(flag_name):
    return FEATURE_FLAGS.get(flag_name, False)

def enable_feature(flag_name):
    FEATURE_FLAGS[flag_name] = True

def disable_feature(flag_name):
    FEATURE_FLAGS[flag_name] = False

# =============================================================================
# 2. 权限系统
# =============================================================================
class PermissionMode(Enum):
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"

@dataclass
class PermissionRule:
    pattern = ""
    allow = True
    def __init__(self, pattern, allow):
        self.pattern = pattern
        self.allow = allow

class PermissionManager:
    def __init__(self):
        self.mode = PermissionMode.DEFAULT
        self.rules = []

    def add_rule(self, pattern, allow):
        self.rules.append(PermissionRule(pattern, allow))

    def set_mode(self, mode):
        self.mode = mode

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
            dangerous_patterns = ["rm -rf", "mkfs", ":(){ :|:&amp; };:", "chmod 777"]
            args_str = str(args).lower()
            for pattern in dangerous_patterns:
                if pattern in args_str:
                    return False
            return False
        return False

    def get_rules(self):
        return self.rules.copy()

    def clear_rules(self):
        self.rules = []

permission_manager = PermissionManager()

# =============================================================================
# 3. 工具系统
# =============================================================================
@dataclass
class ToolContext:
    cwd = ""
    permission_manager = None
    session_id = None
    def __init__(self, cwd, permission_manager=None, session_id=None):
        self.cwd = cwd
        self.permission_manager = permission_manager
        self.session_id = session_id

class Tool:
    name = ""
    description = ""
    def __init__(self):
        pass
    async def execute(self, args, context):
        raise NotImplementedError
    async def check_permissions(self, args, context):
        if context.permission_manager:
            return context.permission_manager.check_permission(self.name, args)
        return True

@dataclass
class ToolConfig:
    name = ""
    description = ""
    input_schema = None
    execute = None
    check_permissions = None
    def __init__(self, name, description, input_schema, execute, check_permissions=None):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.execute = execute
        self.check_permissions = check_permissions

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
                return await config.execute(validated.__dict__, context)
            async def check_permissions(self, args, context):
                if config.check_permissions:
                    return await config.check_permissions(args, context)
                return await super().check_permissions(args, context)
        WrappedTool.__name__ = f"{config.name}Tool"
        return WrappedTool
    return decorator

# =============================================================================
# API 路由
# =============================================================================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/feature-flags', methods=['GET'])
def get_feature_flags():
    return jsonify({'flags': FEATURE_FLAGS})

@app.route('/api/feature-flags/&lt;flag_name&gt;', methods=['POST'])
def toggle_feature_flag(flag_name):
    data = request.json
    enabled = data.get('enabled', True)
    if enabled:
        enable_feature(flag_name)
    else:
        disable_feature(flag_name)
    return jsonify({
        'success': True,
        'flag': flag_name,
        'enabled': is_feature_enabled(flag_name)
    })

@app.route('/api/permission/mode', methods=['GET'])
def get_permission_mode():
    return jsonify({'mode': permission_manager.mode.value})

@app.route('/api/permission/mode', methods=['POST'])
def set_permission_mode():
    data = request.json
    mode_str = data.get('mode', 'default')
    mode_map = {
        'default': PermissionMode.DEFAULT,
        'plan': PermissionMode.PLAN,
        'bypass': PermissionMode.BYPASS,
        'auto': PermissionMode.AUTO
    }
    if mode_str in mode_map:
        permission_manager.set_mode(mode_map[mode_str])
    return jsonify({'success': True, 'mode': permission_manager.mode.value})

@app.route('/api/permission/rules', methods=['GET'])
def get_permission_rules():
    rules = []
    for rule in permission_manager.get_rules():
        rules.append({'pattern': rule.pattern, 'allow': rule.allow})
    return jsonify({'rules': rules})

@app.route('/api/permission/rules', methods=['POST'])
def add_permission_rule():
    data = request.json
    pattern = data.get('pattern')
    allow = data.get('allow', True)
    permission_manager.add_rule(pattern, allow)
    return jsonify({'success': True, 'rule': {'pattern': pattern, 'allow': allow}})

@app.route('/api/permission/check', methods=['POST'])
def check_permission():
    data = request.json
    tool_name = data.get('tool_name')
    args = data.get('args', {})
    allowed = permission_manager.check_permission(tool_name, args)
    return jsonify({'tool_name': tool_name, 'args': args, 'allowed': allowed})

@app.route('/api/permission/rules/clear', methods=['POST'])
def clear_permission_rules():
    permission_manager.clear_rules()
    return jsonify({'success': True})

@app.route('/api/tools/test', methods=['POST'])
def test_tool():
    data = request.json
    tool_name = data.get('tool_name', 'DemoTool')
    input_data = data.get('input', {})
    
    class DemoInput:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)
        def model_dump(self):
            return self.__dict__
    
    async def demo_execute(args, context):
        return f"Tool executed successfully! Args: {args}, CWD: {context.cwd}"
    
    @build_tool(ToolConfig(
        name=tool_name,
        description="Demo tool",
        input_schema=DemoInput,
        execute=demo_execute
    ))
    class DemoTool:
        pass
    
    context = ToolContext(cwd=str(Path(__file__).parent.parent))
    
    import asyncio
    result = asyncio.run(DemoTool().execute(input_data, context))
    
    return jsonify({'success': True, 'result': result})

if __name__ == '__main__':
    print("=" * 60)
    print("🦞 Claude Code Web Demo")
    print("=" * 60)
    print()
    print("访问: http://localhost:5000")
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)

