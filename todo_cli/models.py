from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class Priority(str, Enum):
    """Enumeration for task priority levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def color(self) -> str:
        """Returns the color associated with the priority for CLI output."""
        return {
            Priority.LOW: "green",
            Priority.MEDIUM: "yellow",
            Priority.HIGH: "red",
        }[self]


class Status(str, Enum):
    """Enumeration for task status levels."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

    @property
    def display_name(self) -> str:
        """Returns the human-readable display name for the status."""
        return {
            Status.PENDING: "Pending",
            Status.IN_PROGRESS: "In Progress",
            Status.COMPLETED: "Completed",
        }[self]

    @property
    def color(self) -> str:
        """Returns the color/style associated with the status for CLI output."""
        return {
            Status.PENDING: "cyan",
            Status.IN_PROGRESS: "blue",
            Status.COMPLETED: "strike green",
        }[self]


@dataclass
class TodoItem:
    """Represents a single todo item."""

    id: int
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    status: Status = Status.PENDING
    created_at: str = ""
    due_date: Optional[str] = None
    tags: List[str] = None  # Added tags for requirements

    def __post_init__(self) -> None:
        """Initializes default values after dataclass creation."""
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if self.tags is None:
            self.tags = []

    def to_dict(self) -> Dict[str, Any]:
        """Converts the TodoItem to a dictionary representation."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at,
            "due_date": self.due_date,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TodoItem":
        """Creates a TodoItem instance from a dictionary."""
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", "medium")),
            status=Status(data.get("status", "pending")),
            created_at=data.get("created_at", ""),
            due_date=data.get("due_date"),
            tags=data.get("tags", []),
        )
