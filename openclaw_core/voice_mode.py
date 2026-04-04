
"""
语音模式 - 语音输入支持

基于 Claude Code 的 Voice 系统，参考：claude-code/src/voice/

功能：
- 语音输入处理
- 语音识别集成
- 语音命令
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import asyncio


class VoiceState(Enum):
    """语音状态"""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    ERROR = "error"


@dataclass
class VoiceTranscript:
    """语音转录"""
    text: str
    confidence: float = 0.0
    segments: List[Dict[str, Any]] = field(default_factory=list)
    language: Optional[str] = None
    duration_seconds: float = 0.0


class VoiceRecognizer:
    """语音识别器"""

    def __init__(self):
        self._state: VoiceState = VoiceState.IDLE
        self._current_transcript: Optional[VoiceTranscript] = None
        self._listeners: List[Callable] = []

    def add_listener(self, listener: Callable):
        """添加监听器"""
        self._listeners.append(listener)

    def remove_listener(self, listener: Callable):
        """移除监听器"""
        if listener in self._listeners:
            self._listeners.remove(listener)

    async def start_listening(self) -&gt; bool:
        """
        开始监听

        Returns:
            bool: 是否成功开始
        """
        if self._state != VoiceState.IDLE:
            return False

        self._state = VoiceState.LISTENING
        self._notify_listeners("listening_started")
        return True

    async def stop_listening(self) -&gt; Optional[VoiceTranscript]:
        """
        停止监听

        Returns:
            Optional[VoiceTranscript]: 转录结果
        """
        if self._state != VoiceState.LISTENING:
            return None

        self._state = VoiceState.PROCESSING
        self._notify_listeners("listening_stopped")

        transcript = await self._process_audio()

        if transcript:
            self._current_transcript = transcript
            self._state = VoiceState.IDLE
            self._notify_listeners("transcript_ready", transcript)
            return transcript
        else:
            self._state = VoiceState.ERROR
            self._notify_listeners("recognition_error")
            return None

    async def _process_audio(self) -&gt; Optional[VoiceTranscript]:
        """
        处理音频（占位实现）

        Returns:
            Optional[VoiceTranscript]: 转录结果
        """
        await asyncio.sleep(0.5)
        return None

    def get_state(self) -&gt; VoiceState:
        """获取当前状态"""
        return self._state

    def get_current_transcript(self) -&gt; Optional[VoiceTranscript]:
        """获取当前转录"""
        return self._current_transcript

    def _notify_listeners(self, event: str, data: Any = None):
        """通知监听器"""
        for listener in self._listeners:
            try:
                listener(event, data)
            except Exception:
                pass


class VoiceCommand:
    """语音命令"""

    def __init__(self, name: str, patterns: List[str], handler: Callable):
        self.name = name
        self.patterns = patterns
        self.handler = handler

    def matches(self, text: str) -&gt; bool:
        """检查是否匹配"""
        text_lower = text.lower()
        for pattern in self.patterns:
            if pattern.lower() in text_lower:
                return True
        return False

    async def execute(self, text: str):
        """执行命令"""
        return await self.handler(text)


class VoiceCommandManager:
    """语音命令管理器"""

    def __init__(self):
        self._commands: Dict[str, VoiceCommand] = {}

    def register_command(self, command: VoiceCommand):
        """注册命令"""
        self._commands[command.name] = command

    def unregister_command(self, name: str):
        """注销命令"""
        if name in self._commands:
            del self._commands[name]

    async def process_voice_input(self, text: str) -&gt; Optional[Any]:
        """
        处理语音输入

        Args:
            text: 语音转录文本

        Returns:
            Optional[Any]: 命令执行结果
        """
        for command in self._commands.values():
            if command.matches(text):
                return await command.execute(text)
        return None


class VoiceMode:
    """语音模式"""

    def __init__(self):
        self.recognizer = VoiceRecognizer()
        self.command_manager = VoiceCommandManager()
        self._enabled: bool = False
        self._auto_listen: bool = False

    async def enable(self):
        """启用语音模式"""
        self._enabled = True
        print("Voice mode enabled")

    async def disable(self):
        """禁用语音模式"""
        self._enabled = False
        if self.recognizer.get_state() == VoiceState.LISTENING:
            await self.recognizer.stop_listening()
        print("Voice mode disabled")

    def is_enabled(self) -&gt; bool:
        """是否启用"""
        return self._enabled

    def set_auto_listen(self, enabled: bool):
        """设置自动监听"""
        self._auto_listen = enabled

    async def toggle(self) -&gt; bool:
        """切换语音模式"""
        if self._enabled:
            await self.disable()
            return False
        else:
            await self.enable()
            return True


# 内置语音命令
DEFAULT_VOICE_COMMANDS = [
    VoiceCommand(
        name="stop",
        patterns=["stop", "cancel", "abort"],
        handler=lambda t: {"action": "stop"}
    ),
    VoiceCommand(
        name="clear",
        patterns=["clear", "reset"],
        handler=lambda t: {"action": "clear"}
    ),
    VoiceCommand(
        name="save",
        patterns=["save", "save that", "remember this"],
        handler=lambda t: {"action": "save"}
    ),
]


__all__ = [
    "VoiceState",
    "VoiceTranscript",
    "VoiceRecognizer",
    "VoiceCommand",
    "VoiceCommandManager",
    "VoiceMode",
]

