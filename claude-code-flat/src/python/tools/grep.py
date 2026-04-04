
"""
GrepTool - 内容搜索
"""

import re
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional

from ..core.tool import build_tool, ToolConfig, ToolContext


class GrepInput(BaseModel):
    pattern: str = Field(..., description="要搜索的正则表达式模式")
    path: str = Field(default=".", description="搜索的目录或文件")
    include: Optional[str] = Field(None, description="包含的文件模式")
    exclude: Optional[str] = Field(None, description="排除的文件模式")


async def execute_grep(args: dict, context: ToolContext) -&gt; List[str]:
    path = Path(args["path"])
    if not path.is_absolute():
        path = Path(context.cwd) / path

    pattern = re.compile(args["pattern"])
    results = []

    try:
        if path.is_file():
            files = [path]
        else:
            files = list(path.rglob("*"))

        include_pattern = args.get("include")
        exclude_pattern = args.get("exclude")

        for file_path in files:
            if not file_path.is_file():
                continue

            rel_path = str(file_path.relative_to(path))

            if include_pattern and not re.match(include_pattern, rel_path):
                continue
            if exclude_pattern and re.match(exclude_pattern, rel_path):
                continue

            try:
                content = file_path.read_text()
                for line_num, line in enumerate(content.splitlines(), 1):
                    if pattern.search(line):
                        results.append(f"{rel_path}:{line_num}: {line.rstrip()}")
            except:
                continue

        return results[:100]
    except Exception as e:
        return [f"Error: {str(e)}"]


@build_tool(ToolConfig(
    name="Grep",
    description="在文件中搜索内容",
    input_schema=GrepInput,
    execute=execute_grep
))
class GrepTool:
    pass

