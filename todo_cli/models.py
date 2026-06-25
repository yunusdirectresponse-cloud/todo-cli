from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def color(self) -> str:
        if self == Priority.LOW:
            return "green"
        elif self == Priority.MEDIUM:
            return "yellow"
        else:
            return "red"


class Status(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

    @property
    def display_name(self) -> str:
        if self == Status.PENDING:
            return "Pending"
        elif self == Status.IN_PROGRESS:
            return "In Progress"
        else:
            return "Completed"

    @property
    def color(self) -> str:
        if self == Status.PENDING:
            return "cyan"
        elif self == Status.IN_PROGRESS:
            return "blue"
        else:
            return "strike green"


@dataclass
class TodoItem:
    id: int
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    status: Status = Status.PENDING
    created_at: str = ""
    due_date: Optional[str] = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at,
            "due_date": self.due_date,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TodoItem":
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", "medium")),
            status=Status(data.get("status", "pending")),
            created_at=data.get("created_at", ""),
            due_date=data.get("due_date"),
        )
