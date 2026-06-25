import json
import os
from pathlib import Path
from typing import List, Optional
from todo_cli.models import TodoItem


class TodoStorage:
    def __init__(self, file_path: Optional[Path] = None):
        if file_path:
            self.file_path = Path(file_path)
        else:
            self.file_path = Path.home() / ".todo-cli" / "todos.json"

    def _ensure_directory(self) -> None:
        """Ensure that the parent directory exists."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_all(self) -> List[TodoItem]:
        """Loads all TodoItems from the storage file."""
        if not self.file_path.exists():
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return [TodoItem.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, ValueError):
            # If the file is corrupt, return an empty list or handle gracefully
            return []

    def save_all(self, items: List[TodoItem]) -> None:
        """Saves all TodoItems atomically using a temporary file."""
        self._ensure_directory()
        temp_file = self.file_path.with_suffix(".tmp")
        try:
            data = [item.to_dict() for item in items]
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            # Atomic swap
            os.replace(temp_file, self.file_path)
        except Exception as e:
            if temp_file.exists():
                try:
                    os.remove(temp_file)
                except OSError:
                    pass
            raise e

    def add_item(self, title: str, description: str = "", priority_str: str = "medium", due_date: Optional[str] = None) -> TodoItem:
        """Creates and adds a new TodoItem, returning it."""
        items = self.load_all()
        next_id = max([item.id for item in items], default=0) + 1
        
        from todo_cli.models import Priority, Status
        item = TodoItem(
            id=next_id,
            title=title,
            description=description,
            priority=Priority(priority_str),
            status=Status.PENDING,
            due_date=due_date
        )
        items.append(item)
        self.save_all(items)
        return item

    def get_item_by_id(self, item_id: int) -> Optional[TodoItem]:
        """Retrieve a specific item by ID."""
        items = self.load_all()
        for item in items:
            if item.id == item_id:
                return item
        return None

    def delete_item(self, item_id: int) -> bool:
        """Deletes an item by ID. Returns True if found and deleted, False otherwise."""
        items = self.load_all()
        original_length = len(items)
        items = [item for item in items if item.id != item_id]
        if len(items) < original_length:
            self.save_all(items)
            return True
        return False

    def update_item(self, updated_item: TodoItem) -> None:
        """Updates an existing item with the same ID."""
        items = self.load_all()
        for i, item in enumerate(items):
            if item.id == updated_item.id:
                items[i] = updated_item
                break
        else:
            items.append(updated_item)
        self.save_all(items)
