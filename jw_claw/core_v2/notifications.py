from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Notification:
    notification_id: str
    kind: str
    title: str
    body: str = ""
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "notification_id": self.notification_id,
            "kind": self.kind,
            "title": self.title,
            "body": self.body,
            "metadata": deepcopy(self.metadata),
            "created_at": self.created_at.isoformat(),
        }


class NotificationCenter:
    def __init__(self):
        self._items: list[Notification] = []

    def publish(self, notification: Notification) -> None:
        self._items.append(
            Notification(
                notification_id=notification.notification_id,
                kind=notification.kind,
                title=notification.title,
                body=notification.body,
                metadata=deepcopy(notification.metadata),
                created_at=notification.created_at,
            )
        )

    def list_recent(self, limit: int = 20, kind: str | None = None) -> list[Notification]:
        items = self._items
        if kind:
            items = [item for item in items if item.kind == kind]
        recent = list(reversed(items[-limit:]))
        return [
            Notification(
                notification_id=item.notification_id,
                kind=item.kind,
                title=item.title,
                body=item.body,
                metadata=deepcopy(item.metadata),
                created_at=item.created_at,
            )
            for item in recent
        ]
