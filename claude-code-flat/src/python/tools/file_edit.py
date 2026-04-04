
"""
FileEditTool - 编辑文件（字符串替换）
"""

from pydantic import BaseModel, Field
from pathlib import Path

from ..core.tool import build_tool, ToolConfig, ToolContext


class FileEditInput(BaseModel):
    path: str = Field(..., description="要编辑的文件路径")
    old_str: str = Field(..., description="要替换的旧字符串")
    new_str: str = Field(..., description="新字符串")


async def execute_file_edit(args: dict, context: ToolContext) -&gt; str:
    path = Path(args["path"])
    if not path.is_absolute():
        path = Path(context.cwd) / path

    if not path.exists():
        return f"Error: File not found: {path}"

    try:
        content = path.read_text()

        if args["old_str"] not in content:
            return f"Error: Old string not found in file"

        new_content = content.replace(args["old_str"], args["new_str"])
        path.write_text(new_content)

        return f"Successfully edited {path}"
    except Exception as e:
        return f"Error editing file: {str(e)}"


@build_tool(ToolConfig(
    name="FileEdit",
    description="通过字符串替换编辑文件",
    input_schema=FileEditInput,
    execute=execute_file_edit
))
class FileEditTool:
    pass

