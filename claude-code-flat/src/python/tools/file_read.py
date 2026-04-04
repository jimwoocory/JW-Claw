
"""
FileReadTool - 读取文件
"""

from pydantic import BaseModel, Field
from pathlib import Path
from typing import Optional, List

from ..core.tool import build_tool, ToolConfig, ToolContext


class FileReadInput(BaseModel):
    path: str = Field(..., description="要读取的文件路径")
    offset: Optional[int] = Field(None, description="起始偏移量")
    limit: Optional[int] = Field(None, description="读取的最大字节数")


async def execute_file_read(args: dict, context: ToolContext) -&gt; str:
    path = Path(args["path"])
    if not path.is_absolute():
        path = Path(context.cwd) / path

    if not path.exists():
        return f"Error: File not found: {path}"

    if path.is_dir():
        return f"Error: {path} is a directory"

    try:
        content = path.read_text()

        offset = args.get("offset")
        limit = args.get("limit")

        if offset is not None:
            content = content[offset:]
        if limit is not None:
            content = content[:limit]

        return content
    except Exception as e:
        return f"Error reading file: {str(e)}"


@build_tool(ToolConfig(
    name="FileRead",
    description="读取文件内容",
    input_schema=FileReadInput,
    execute=execute_file_read
))
class FileReadTool:
    pass

