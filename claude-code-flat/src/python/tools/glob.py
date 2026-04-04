
"""
GlobTool - 文件模式匹配
"""

from pathlib import Path
from pydantic import BaseModel, Field
from typing import List

from ..core.tool import build_tool, ToolConfig, ToolContext


class GlobInput(BaseModel):
    pattern: str = Field(..., description="Glob 模式，如 '*.py' 或 '**/*.ts'")
    cwd: str = Field(None, description="搜索的根目录")


async def execute_glob(args: dict, context: ToolContext) -&gt; List[str]:
    cwd = Path(args.get("cwd") or context.cwd)

    try:
        matches = list(cwd.glob(args["pattern"]))
        return [str(m.relative_to(cwd)) for m in matches]
    except Exception as e:
        return [f"Error: {str(e)}"]


@build_tool(ToolConfig(
    name="Glob",
    description="使用 Glob 模式搜索文件",
    input_schema=GlobInput,
    execute=execute_glob
))
class GlobTool:
    pass

