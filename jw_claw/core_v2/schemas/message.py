from __future__ import annotations

from copy import deepcopy
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


class MessageType(str, Enum):
    TEXT = "text"
    COMMAND = "command"
    IMAGE = "image"
    FILE = "file"
    EVENT = "event"


class MessageSource(str, Enum):
    ASTRBOT = "astrbot"
    WEBHOOK = "webhook"
    API = "api"
    SCHEDULED = "scheduled"


@dataclass
class Message:
    id: str = ""
    content: str = ""
    message_type: MessageType = MessageType.TEXT
    source: MessageSource = MessageSource.ASTRBOT
    sender_id: str = ""
    sender_name: str = ""
    group_id: str = ""
    channel_id: str = ""
    raw_event: Any = None
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "message_type": self.message_type.value,
            "source": self.source.value,
            "sender_id": self.sender_id,
            "sender_name": self.sender_name,
            "group_id": self.group_id,
            "channel_id": self.channel_id,
            "metadata": deepcopy(self.metadata),
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_astrbot_event(cls, event) -> "Message":
        try:
            from astrbot.api.event import AstrMessageEvent
        except ModuleNotFoundError:
            return cls(
                content=getattr(event, "message_str", "") or getattr(event, "content", "") or str(event),
                source=MessageSource.API,
                raw_event=event,
            )

        if isinstance(event, AstrMessageEvent):
            return cls(
                id=str(getattr(event, "message_id", "")),
                content=getattr(event, "message_str", "") or "",
                message_type=MessageType.TEXT,
                source=MessageSource.ASTRBOT,
                sender_id=getattr(event, "sender_id", ""),
                sender_name=getattr(event, "sender_nickname", ""),
                group_id=str(getattr(event, "group_id", "")),
                channel_id=str(getattr(event, "platform", "")),
                raw_event=event,
                metadata={
                    "is_tome": getattr(event, "is_tome", False),
                    "role": getattr(event, "role", None),
                    "platform": getattr(event, "platform", ""),
                },
            )
        return cls(
            content=getattr(event, "message_str", "") or getattr(event, "content", "") or str(event),
            source=MessageSource.API,
            raw_event=event,
        )

    def is_command(self) -> bool:
        return self.message_type == MessageType.COMMAND or (
            self.content.startswith("/") if self.content else False
        )

    def extract_command(self) -> tuple[str, str | None]:
        if not self.is_command() or not self.content:
            return "", None
        parts = self.content.split(None, 1)
        cmd = parts[0].lstrip("/")
        arg = parts[1] if len(parts) > 1 else None
        return cmd, arg

    def __repr__(self):
        return f"Message(type={self.message_type.value}, content={self.content[:50]}...)"
