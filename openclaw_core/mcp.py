
"""
MCP（Model Context Protocol）集成模块

基于 Claude Code 的 MCP 实现，让 Openclaw 可以：
1. 作为 MCP 客户端 - 消费外部 MCP 服务器的工具
2. 作为 MCP 服务器 - 暴露 Openclaw 的功能给其他 AI

参考：claude-code/src/services/mcp/
"""

import asyncio
import json
import os
import sys
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class MCPServerConfig:
    """
    MCP 服务器配置
    """
    name: str
    command: str
    args: list = field(default_factory=list)
    env: dict = field(default_factory=dict)


@dataclass
class MCPTool:
    """
    MCP 工具定义
    """
    name: str
    description: str
    inputSchema: dict


class MCPServerConnection(ABC):
    """
    MCP 服务器连接基类
    """

    @abstractmethod
    async def initialize(self):
        """初始化连接"""
        pass

    @abstractmethod
    async def list_tools(self):
        """列出所有工具"""
        pass

    @abstractmethod
    async def call_tool(self, name, arguments):
        """调用工具"""
        pass

    @abstractmethod
    async def close(self):
        """关闭连接"""
        pass


class StdioMCPServerConnection(MCPServerConnection):
    """
    基于 stdio 的 MCP 服务器连接

    参考：claude-code/src/services/mcp/
    """

    def __init__(self, config):
        self.config = config
        self.process = None
        self._next_id = 1
        self._pending_requests = {}

    async def initialize(self):
        """初始化连接"""
        env = dict(os.environ)
        env.update(self.config.env)

        self.process = await asyncio.create_subprocess_exec(
            self.config.command,
            *self.config.args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
        )

        asyncio.create_task(self._read_stdout())
        asyncio.create_task(self._read_stderr())

        await self._send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "Openclaw",
                "version": "0.1.0"
            }
        })

    async def list_tools(self):
        """列出所有工具"""
        response = await self._send_request("tools/list", {})
        tools = []
        for tool in response.get("tools", []):
            tools.append(MCPTool(
                name=tool["name"],
                description=tool["description"],
                inputSchema=tool.get("inputSchema", {})
            ))
        return tools

    async def call_tool(self, name, arguments):
        """调用工具"""
        response = await self._send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })
        return response.get("content", [])

    async def close(self):
        """关闭连接"""
        if self.process:
            self.process.terminate()
            await self.process.wait()

    async def _send_request(self, method, params):
        """发送请求"""
        request_id = self._next_id
        self._next_id += 1

        future = asyncio.Future()
        self._pending_requests[request_id] = future

        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            "params": params
        }

        if self.process and self.process.stdin:
            self.process.stdin.write(
                (json.dumps(request) + "\n").encode()
            )
            await self.process.stdin.drain()

        return await future

    async def _read_stdout(self):
        """读取 stdout"""
        if not self.process or not self.process.stdout:
            return

        while True:
            line = await self.process.stdout.readline()
            if not line:
                break

            try:
                message = json.loads(line.decode().strip())
                if "id" in message and message["id"] in self._pending_requests:
                    future = self._pending_requests.pop(message["id"])
                    if "result" in message:
                        future.set_result(message["result"])
                    elif "error" in message:
                        future.set_exception(Exception(message["error"]))
            except Exception as e:
                print(f"MCP stdout error: {e}")

    async def _read_stderr(self):
        """读取 stderr"""
        if not self.process or not self.process.stderr:
            return

        while True:
            line = await self.process.stderr.readline()
            if not line:
                break
            print(f"MCP stderr: {line.decode().strip()}")


class MCPClient:
    """
    MCP 客户端

    管理多个 MCP 服务器连接
    """

    def __init__(self):
        self.servers = {}

    async def add_server(self, config):
        """添加 MCP 服务器"""
        server = StdioMCPServerConnection(config)
        await server.initialize()
        self.servers[config.name] = server

    async def list_all_tools(self):
        """列出所有服务器的所有工具"""
        all_tools = {}
        for name, server in self.servers.items():
            tools = await server.list_tools()
            all_tools[name] = tools
        return all_tools

    async def call_tool(self, server_name, tool_name, arguments):
        """调用工具"""
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")
        return await self.servers[server_name].call_tool(tool_name, arguments)

    async def close_all(self):
        """关闭所有服务器连接"""
        for server in self.servers.values():
            await server.close()
        self.servers.clear()


class MCPServer:
    """
    MCP 服务器

    暴露 Openclaw 的功能给其他 AI
    """

    def __init__(self):
        self.tools = {}

    def register_tool(self, name, description, input_schema, handler):
        """注册工具"""
        self.tools[name] = {
            "description": description,
            "inputSchema": input_schema,
            "handler": handler
        }

    async def run_stdio_server(self):
        """运行 stdio 服务器"""
        while True:
            try:
                line = await asyncio.to_thread(sys.stdin.readline)
                if not line:
                    break

                request = json.loads(line.strip())
                response = await self._handle_request(request)

                print(json.dumps(response))
                sys.stdout.flush()
            except Exception as e:
                print(json.dumps({
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"message": str(e)}
                }))
                sys.stdout.flush()

    async def _handle_request(self, request):
        """处理请求"""
        method = request.get("method")

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "Openclaw",
                        "version": "0.1.0"
                    }
                }
            }

        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "tools": [
                        {
                            "name": name,
                            "description": tool["description"],
                            "inputSchema": tool["inputSchema"]
                        }
                        for name, tool in self.tools.items()
                    ]
                }
            }

        elif method == "tools/call":
            tool_name = request["params"]["name"]
            arguments = request["params"]["arguments"]

            if tool_name not in self.tools:
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {"message": f"Tool '{tool_name}' not found"}
                }

            result = await self.tools[tool_name]["handler"](arguments)

            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result)
                        }
                    ]
                }
            }

        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "error": {"message": f"Unknown method '{method}'"}
        }


__all__ = [
    "MCPServerConfig",
    "MCPTool",
    "MCPServerConnection",
    "StdioMCPServerConnection",
    "MCPClient",
    "MCPServer",
]

