import pytest
from pathlib import Path
from todo_cli.storage import TodoStorage
from todo_cli.models import Priority, Status, TodoItem

@pytest.fixture
def storage(tmp_path):
    storage_file = tmp_path / "todos.json"
    return TodoStorage(file_path=storage_file)

def test_add_item(storage):
    item = storage.add_item(title="Test Task", description="Description", priority_str="high")
    assert item.title == "Test Task"
    assert item.priority == Priority.HIGH
    assert item.status == Status.PENDING
    
    items = storage.load_all()
    assert len(items) == 1
    assert items[0].title == "Test Task"

def test_delete_item(storage):
    item = storage.add_item(title="Task to delete")
    assert storage.delete_item(item.id) is True
    assert len(storage.load_all()) == 0

def test_update_item(storage):
    item = storage.add_item(title="Task to update")
    item.status = Status.COMPLETED
    storage.update_item(item)
    
    updated_item = storage.get_item_by_id(item.id)
    assert updated_item.status == Status.COMPLETED
