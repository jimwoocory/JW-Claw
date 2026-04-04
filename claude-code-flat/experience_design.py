
"""
体验 claude-code-flat 的核心设计 - 简化版本
"""

print("=" * 70)
print("🦞 Claude Code Flat - 设计体验")
print("=" * 70)
print()

# ====================== 1. 功能标志系统 ======================
print("【1/3】功能标志系统")
print("-" * 70)
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent / "src" / "python"))
    
    # 直接导入 feature_flags 模块，绕过 __init__.py
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "feature_flags", 
        str(Path(__file__).parent / "src" / "python" / "core" / "feature_flags.py")
    )
    feature_flags = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(feature_flags)
    
    FEATURE_FLAGS = feature_flags.FEATURE_FLAGS
    is_feature_enabled = feature_flags.is_feature_enabled
    enable_feature = feature_flags.enable_feature
    disable_feature = feature_flags.disable_feature
    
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
except Exception as e:
    print(f"❌ 功能标志系统演示失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70 + "\n")

# ====================== 2. 权限系统 ======================
print("【2/3】权限系统")
print("-" * 70)
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent / "src" / "python"))
    
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "permission", 
        str(Path(__file__).parent / "src" / "python" / "core" / "permission.py")
    )
    permission = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(permission)
    
    PermissionManager = permission.PermissionManager
    PermissionMode = permission.PermissionMode
    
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
except Exception as e:
    print(f"❌ 权限系统演示失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70 + "\n")

# ====================== 3. 工具系统 ======================
print("【3/3】工具系统")
print("-" * 70)
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent / "src" / "python"))
    
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "tool", 
        str(Path(__file__).parent / "src" / "python" / "core" / "tool.py")
    )
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    
    Tool = tool.Tool
    ToolContext = tool.ToolContext
    build_tool = tool.build_tool
    ToolConfig = tool.ToolConfig
    
    from pydantic import BaseModel
    import asyncio
    
    print("✅ 工具基类和工厂导入成功")
    
    # 定义一个简单工具
    class HelloInput(BaseModel):
        name: str
    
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
    
    context = ToolContext(cwd=str(Path(__file__).parent))
    
    # 测试工具执行
    result = asyncio.run(HelloTool().execute({"name": "OpenClaw"}, context))
    print(f"\n✅ 工具执行结果: {result}")
    
    print("\n✅ 工具系统演示完成！")
    print("💡 所有工具都使用统一的 build_tool 工厂模式")
except Exception as e:
    print(f"❌ 工具系统演示失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("🎉 所有设计体验完成！")
print("=" * 70)

