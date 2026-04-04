
"""
FileWriteTool - 写入文件
"""

from pydantic import BaseModel, Field
from pathlib import Path

from ..core.tool import build_tool, ToolConfig, ToolContext


class FileWriteInput(BaseModel):
    path: str = Field(..., description="要写入的文件路径")
    content: str = Field(..., description="要写入的内容")
    append: bool = Field(default=False, description="是否追加模式")


async def execute_file_write(args: dict, context: ToolContext) -&gt; str:
    path = Path(args["path"])
    if not path.is_absolute():
        path = Path(context.cwd) / path

    try:
        mode = "a" if args["append"] else "w"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args["content"])
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


@build_tool(ToolConfig(
    name="FileWrite",
    description="创建或覆盖文件",
    input_schema=FileWriteInput,
    execute=execute_file_write
))
class FileWriteTool:
    pass

