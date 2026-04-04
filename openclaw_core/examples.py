
"""
Openclaw Core 使用示例 - 所有功能都适用，不只是 RAGFlow
"""

print("=" * 60)
print("Openclaw Core - 使用示例")
print("=" * 60)
print()

print("示例 1：功能标志系统（适用于所有功能）")
print("-" * 60)

from openclaw_core import (
    FEATURE_FLAGS,
    is_feature_enabled,
    enable_feature,
    disable_feature,
    get_feature_status,
    feature,
)

print("当前所有功能状态：")
status = get_feature_status()
for flag, enabled in status.items():
    icon = "✅" if enabled else "❌"
    print(f"  {icon} {flag}")

print()
print("不仅 RAGFLOW，所有功能都可以控制：")
print("  - RAGFLOW")
print("  - ASTRBOT")
print("  - CLAWTEAM")
print("  - STAR_OFFICE_UI")
print("  - LOSSLESS_CONTEXT")
print("  - MEMORY_LANCEDB")
print("  - AUTO_CRAWLER")
print()

print("示例 2：统一工具工厂（适用于所有 Skills）")
print("-" * 60)

from openclaw_core import ToolConfig, ToolContext, build_skill
from pydantic import BaseModel, Field

print("可以用于你现有的 11 个 Skills：")
print("  - brand-marketing")
print("  - budget-management")
print("  - clawteam")
print("  - creative-design")
print("  - data-analytics")
print("  - event-planning")
print("  - pr-management")
print("  - ragflow-api-skill")
print("  - client-project-management")
print("  - creative-copywriting")
print()

print("示例：为 clawteam skill 使用统一工厂")


class ClawTeamInput(BaseModel):
    task: str = Field(..., description="任务描述")
    team_size: int = Field(default=3, description="团队大小")


async def execute_clawteam(args: dict, context: ToolContext):
    print(f"  执行 ClawTeam: {args['task']}")
    print(f"  团队大小: {args['team_size']}")
    return {"status": "success"}


@build_skill(ToolConfig(
    name="clawteam",
    description="多 Agent 协作技能",
    input_schema=ClawTeamInput,
    execute=execute_clawteam,
))
class ClawTeamSkill:
    pass


print()
print("示例 3：权限系统（适用于所有工具）")
print("-" * 60)

from openclaw_core import PermissionManager, PermissionMode

manager = PermissionManager()

print("不仅适用于文件工具，所有工具都可以控制权限：")
print("  - FileRead/Write/Edit")
print("  - Bash")
print("  - Glob/Grep")
print("  - ClawTeam 工具")
print("  - Skill 执行")
print()

print("添加通用权限规则：")
manager.add_rule("FileRead(*)", allow=True)
manager.add_rule("Bash(git *)", allow=True)
manager.add_rule("ClawTeam(*)", allow=True)
manager.add_rule("Bash(rm -rf *)", allow=False)
manager.add_rule("Skill(*-marketing)", allow=True)

print()
print("4 种权限模式：")
for mode in PermissionMode:
    print(f"  - {mode.value}")

print()
print("=" * 60)
print("总结：这 3 个模块都是通用的，")
print("适用于 Openclaw 的所有功能，不只是 RAGFlow！")
print("=" * 60)

