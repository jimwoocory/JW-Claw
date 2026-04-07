from __future__ import annotations

from .schemas.message import Message
from .schemas.result import Result, OutputFormat


class Formatter:
    def __init__(self):
        self._formatters = {
            OutputFormat.PLAIN_TEXT: self._format_plain_text,
            OutputFormat.MARKDOWN: self._format_markdown,
            OutputFormat.RICH_CARD: self._format_rich_card,
            OutputFormat.ACTION: self._format_action,
        }
        self.default_format = OutputFormat.MARKDOWN

    def format(self, result: Result, message: Message | None = None, output_format: OutputFormat | None = None) -> Result:
        fmt = output_format or result.output_format or self.default_format
        formatter_fn = self._formatters.get(fmt, self._format_plain_text)

        formatted_content = formatter_fn(result, message)
        result.output_format = fmt
        result.content = formatted_content
        return result

    def register_format(self, fmt: OutputFormat, formatter_fn):
        self._formatters[fmt] = formatter_fn

    def _format_plain_text(self, result: Result, message: Message | None = None) -> str:
        content = result.content or ""
        lines = content.split("\n")
        cleaned = []
        for line in lines:
            stripped = line.strip()
            if stripped:
                emoji_cleaned = "".join(c for c in stripped if ord(c) > 31 or c in "\n\t")
                cleaned.append(emoji_cleaned)
        return "\n".join(cleaned)

    def _format_markdown(self, result: Result, message: Message | None = None) -> str:
        content = result.content or ""
        if result.result_type.value == "error":
            return f"❌ **错误**: {result.error_message or content}"
        if not content.strip():
            return "（无返回内容）"
        if result.review_notes:
            notes_str = "\n".join(f"> ⚠️ {note}" for note in result.review_notes)
            content = f"{notes_str}\n\n{content}"
        return content

    def _format_rich_card(self, result: Result, message: Message | None = None) -> str:
        content = result.content or ""
        title = content.split("\n")[0][:50] if content else "JW-Claw Response"
        body = "\n".join(content.split("\n")[1:]) if "\n" in content else content
        card = f"""---
title: {title}
body: |
{body}
metadata:
  task_id: {result.task_id or 'N/A'}
  execution_time: {result.execution_time_ms}ms
---"""
        return card

    def _format_action(self, result: Result, message: Message | None = None) -> str:
        if result.actions:
            action_lines = []
            for action in result.actions:
                atype = action.get("type", "unknown")
                target = action.get("target", "")
                reason = action.get("reason", "")
                action_lines.append(f"- [{atype.upper()}] {target}: {reason}")
            return "\n".join(action_lines)
        return result.content or "(无操作)"

    def auto_detect_format(self, content: str, message: Message | None = None) -> OutputFormat:
        if not content:
            return OutputFormat.PLAIN_TEXT
        has_emoji = any(ord(c) > 0x1F000 for c in content[:200])
        has_md = any(marker in content for marker in ["#", "**", "`", "- ["])
        has_structure = content.count("\n") > 3

        if has_md or (has_emoji and has_structure):
            return OutputFormat.MARKDOWN
        if len(content) < 200:
            return OutputFormat.PLAIN_TEXT
        return OutputFormat.MARKDOWN
