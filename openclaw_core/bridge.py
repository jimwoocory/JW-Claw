
"""
Bridge 系统（IDE 集成）- 双向通信层

基于 Claude Code 的 Bridge 系统，参考：claude-code/src/bridge/

功能：
- 双向通信协议
- JWT 认证
- 权限代理
- IDE 扩展集成（VS Code、JetBrains）
"""

import asyncio
import json
import jwt
import secrets
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from datetime import datetime, timedelta


class BridgeMessageType(Enum):
    """Bridge 消息类型"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class BridgeMessage:
    """Bridge 消息"""
    id: Optional[str] = None
    type: BridgeMessageType = BridgeMessageType.REQUEST
    method: Optional[str] = None
    params: Dict[str, Any] = field(default_factory=dict)
    result: Optional[Any] = None
    error: Optional[str] = None


class JWTManager:
    """JWT 认证管理器"""

    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or secrets.token_hex(32)

    def generate_token(self, payload: Dict[str, Any], expires_in: int = 3600) -&gt; str:
        """
        生成 JWT Token

        Args:
            payload: Token 载荷
            expires_in: 过期时间（秒）

        Returns:
            str: JWT Token
        """
        payload = payload.copy()
        payload["exp"] = datetime.utcnow() + timedelta(seconds=expires_in)
        payload["iat"] = datetime.utcnow()
        return jwt.encode(payload, self.secret_key, algorithm="HS256")

    def verify_token(self, token: str) -&gt; Optional[Dict[str, Any]]:
        """
        验证 JWT Token

        Args:
            token: JWT Token

        Returns:
            Optional[Dict[str, Any]]: 解码后的载荷，无效返回 None
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except Exception:
            return None


class BridgePermissionCallbacks:
    """Bridge 权限回调"""

    def __init__(self):
        self.on_permission_request: Optional[Callable] = None
        self.on_permission_granted: Optional[Callable] = None
        self.on_permission_denied: Optional[Callable] = None

    def set_on_permission_request(self, callback: Callable):
        """设置权限请求回调"""
        self.on_permission_request = callback

    def set_on_permission_granted(self, callback: Callable):
        """设置权限授予回调"""
        self.on_permission_granted = callback

    def set_on_permission_denied(self, callback: Callable):
        """设置权限拒绝回调"""
        self.on_permission_denied = callback


class BridgeMain:
    """Bridge 主循环"""

    def __init__(self):
        self.jwt_manager = JWTManager()
        self.permission_callbacks = BridgePermissionCallbacks()
        self._handlers: Dict[str, Callable] = {}
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._running: bool = False

    def register_handler(self, method: str, handler: Callable):
        """注册消息处理器"""
        self._handlers[method] = handler

    async def start(self):
        """启动 Bridge"""
        self._running = True
        print("Bridge started")

    async def stop(self):
        """停止 Bridge"""
        self._running = False
        print("Bridge stopped")

    async def handle_message(self, message: BridgeMessage) -&gt; BridgeMessage:
        """
        处理 Bridge 消息

        Args:
            message: 输入消息

        Returns:
            BridgeMessage: 响应消息
        """
        if message.type == BridgeMessageType.REQUEST:
            if message.method in self._handlers:
                try:
                    result = await self._handlers[message.method](message.params)
                    return BridgeMessage(
                        id=message.id,
                        type=BridgeMessageType.RESPONSE,
                        result=result
                    )
                except Exception as e:
                    return BridgeMessage(
                        id=message.id,
                        type=BridgeMessageType.ERROR,
                        error=str(e)
                    )
            else:
                return BridgeMessage(
                    id=message.id,
                    type=BridgeMessageType.ERROR,
                    error=f"Unknown method: {message.method}"
                )

        return message


class REPLBridge:
    """REPL 会话 Bridge"""

    def __init__(self, bridge_main: BridgeMain):
        self.bridge_main = bridge_main
        self.session_id: Optional[str] = None
        self.session_data: Dict[str, Any] = {}

    async def start_session(self, session_id: str):
        """启动会话"""
        self.session_id = session_id
        self.session_data = {"created_at": datetime.now().isoformat()}
        print(f"REPL session started: {session_id}")

    async def end_session(self):
        """结束会话"""
        if self.session_id:
            print(f"REPL session ended: {self.session_id}")
            self.session_id = None
            self.session_data = {}


class SessionRunner:
    """会话执行器"""

    def __init__(self, bridge_main: BridgeMain):
        self.bridge_main = bridge_main
        self._running_sessions: Dict[str, REPLBridge] = {}

    async def create_session(self, session_id: str) -&gt; REPLBridge:
        """创建会话"""
        bridge = REPLBridge(self.bridge_main)
        await bridge.start_session(session_id)
        self._running_sessions[session_id] = bridge
        return bridge

    async def destroy_session(self, session_id: str):
        """销毁会话"""
        if session_id in self._running_sessions:
            await self._running_sessions[session_id].end_session()
            del self._running_sessions[session_id]


# 内置 Bridge 处理器
async def handle_ping(params: Dict[str, Any]) -&gt; Dict[str, Any]:
    """处理 ping 请求"""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


async def handle_get_status(params: Dict[str, Any]) -&gt; Dict[str, Any]:
    """处理状态请求"""
    return {
        "status": "active",
        "version": "0.7.0",
        "uptime": 0
    }


__all__ = [
    "BridgeMessageType",
    "BridgeMessage",
    "JWTManager",
    "BridgePermissionCallbacks",
    "BridgeMain",
    "REPLBridge",
    "SessionRunner",
]

