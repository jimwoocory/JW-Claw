from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class ResultType(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    PARTIAL = "partial"
    BLOCKED = "blocked"
    REDIRECT = "redirect"


class OutputFormat(str, Enum):
    PLAIN_TEXT = "plain_text"
    MARKDOWN = "markdown"
    RICH_CARD = "rich_card"
    ACTION = "action"
    STREAM = "stream"


@dataclass
class Result:
    result_type: ResultType = ResultType.SUCCESS
    content: str = ""
    output_format: OutputFormat = OutputFormat.PLAIN_TEXT
    metadata: dict = field(default_factory=dict)
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    task_id: Optional[str] = None
    execution_time_ms: int = 0
    review_notes: list[str] = field(default_factory=list)
    actions: list[dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def success(self, content: str, **kwargs) -> "Result":
        self.result_type = ResultType.SUCCESS
        self.content = content
        self.metadata.update(kwargs)
        return self

    def failure(self, error: str, code: str = "UNKNOWN_ERROR") -> "Result":
        self.result_type = ResultType.ERROR
        self.error_message = error
        self.error_code = code
        return self

    def blocked(self, reason: str, reviewer: str = "unknown") -> "Result":
        self.result_type = ResultType.BLOCKED
        self.error_message = f"[{reviewer}] {reason}"
        self.review_notes.append(reason)
        return self

    def partial(self, content: str, warning: str = "") -> "Result":
        self.result_type = ResultType.PARTIAL
        self.content = content
        if warning:
            self.review_notes.append(warning)
        return self

    def redirect(self, target: str, reason: str = "") -> "Result":
        self.result_type = ResultType.REDIRECT
        self.actions.append({"type": "redirect", "target": target, "reason": reason})
        return self

    def add_action(self, action_type: str, **kwargs):
        self.actions.append({"type": action_type, **kwargs})

    def to_dict(self) -> dict:
        return {
            "result_type": self.result_type.value,
            "content": self.content,
            "output_format": self.output_format.value,
            "metadata": deepcopy(self.metadata),
            "error_message": self.error_message,
            "error_code": self.error_code,
            "task_id": self.task_id,
            "execution_time_ms": self.execution_time_ms,
            "review_notes": list(self.review_notes),
            "actions": deepcopy(self.actions),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def is_ok(self) -> bool:
        return self.result_type in (ResultType.SUCCESS, ResultType.PARTIAL)

    def __repr__(self):
        return f"Result(type={self.result_type.value}, content={self.content[:50]}...)"
