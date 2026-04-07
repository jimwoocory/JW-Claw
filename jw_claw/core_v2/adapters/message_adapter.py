from __future__ import annotations

import re
from typing import Any

from ..schemas.message import Message, MessageType, MessageSource


class MessageAdapter:
    def __init__(self):
        self._command_pattern = re.compile(r"^(/[\w_]+)(?:\s+(.*))?$")
        self._supported_sources = {
            "astrbot": self._adapt_astrbot,
            "webhook": self._adapt_webhook,
            "api": self._adapt_api,
        }

    def adapt(self, raw_event: Any) -> Message:
        source = self._detect_source(raw_event)
        adapter = self._supported_sources.get(source.value, self._adapt_generic)
        return adapter(raw_event)

    def _detect_source(self, raw_event: Any) -> MessageSource:
        type_name = type(raw_event).__name__
        module = type(raw_event).__module__ or ""
        if "astrbot" in module.lower() or "AstrMessageEvent" in type_name:
            return MessageSource.ASTRBOT
        if "dict" in type_name.lower():
            return MessageSource.API
        return MessageSource.API

    def _adapt_astrbot(self, event: Any) -> Message:
        return Message.from_astrbot_event(event)

    def _adapt_webhook(self, data: dict) -> Message:
        content = data.get("message", data.get("text", data.get("content", "")))
        metadata = {"raw_webhook": data}
        incoming_metadata = data.get("metadata", {})
        if isinstance(incoming_metadata, dict):
            metadata.update(incoming_metadata)
        return Message(
            id=data.get("id", data.get("message_id", "")),
            content=str(content),
            message_type=MessageType.TEXT,
            source=MessageSource.WEBHOOK,
            sender_id=data.get("user_id", data.get("sender_id", "")),
            sender_name=data.get("username", data.get("sender_name", "")),
            group_id=data.get("group_id", data.get("chat_id", "")),
            metadata=metadata,
        )

    def _adapt_api(self, data: Any) -> Message:
        if isinstance(data, dict):
            return self._adapt_webhook(data)
        return Message(content=str(data), source=MessageSource.API, raw_event=data)

    def _adapt_generic(self, raw: Any) -> Message:
        content = getattr(raw, "message_str", None) or getattr(raw, "content", "") or str(raw)
        return Message(content=content, raw_event=raw)

    def normalize_command(self, message: Message) -> tuple[str, str | None]:
        if not message.content:
            return "", None
        match = self._command_pattern.match(message.content.strip())
        if match:
            cmd = match.group(1).lstrip("/")
            arg = match.group(2)
            message.message_type = MessageType.COMMAND
            return cmd, arg
        return "", None

    def batch_adapt(self, events: list[Any]) -> list[Message]:
        return [self.adapt(event) for event in events]
