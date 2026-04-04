
"""
BashTool - 执行 Shell 命令
"""

import asyncio
import subprocess
from pydantic import BaseModel, Field

from ..core.tool import build_tool, ToolConfig, ToolContext


class BashInput(BaseModel):
    command: str = Field(..., description="要执行的 Shell 命令")
    cwd: str = Field(None, description="工作目录")


async def execute_bash(args: dict, context: ToolContext) -&gt; str:
    cwd = args.get("cwd") or context.cwd

    try:
        proc = await asyncio.create_subprocess_shell(
            args["command"],
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await proc.communicate()

        output = []
        if stdout:
            output.append(stdout.decode())
        if stderr:
            output.append(f"STDERR:\n{stderr.decode()}")

        return "\n".join(output) if output else "Command executed successfully (no output)"
    except Exception as e:
        return f"Error executing command: {str(e)}"


@build_tool(ToolConfig(
    name="Bash",
    description="执行 Shell 命令",
    input_schema=BashInput,
    execute=execute_bash
))
class BashTool:
    pass

