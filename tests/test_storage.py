import pytest
from todo_cli.storage import TodoStorage
from todo_cli.models import Priority, Status


@pytest.fixture
def storage(tmp_path):
    storage_file = tmp_path / "todos.json"
    return TodoStorage(file_path=storage_file)


def test_add_item(storage):
    item = storage.add_item(
        title="Test Task", description="Description", priority_str="high"
    )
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


def test_export_import(storage, tmp_path):
    storage.add_item(title="Task 1")
    export_file = tmp_path / "export.json"
    storage.export_to_file(export_file)

    # Create new storage instance to import into
    new_storage = TodoStorage(file_path=tmp_path / "new_todos.json")
    new_storage.import_from_file(export_file)

    items = new_storage.load_all()
    assert len(items) == 1
    assert items[0].title == "Task 1"


def test_tags(storage):
    item = storage.add_item(title="Task with tags")
    item.tags = ["work", "urgent"]
    storage.update_item(item)

    updated_item = storage.get_item_by_id(item.id)
    assert updated_item.tags == ["work", "urgent"]


def test_corrupt_storage(storage):
    # Manually corrupt the file
    storage.file_path.write_text("{corrupt json")

    # Should not raise exception and return empty list
    items = storage.load_all()
    assert items == []

    # Should have renamed the file
    assert storage.file_path.with_suffix(".corrupt").exists()


def test_import_rejects_non_array_json(storage, tmp_path):
    import_file = tmp_path / "invalid.json"
    import_file.write_text('{"title": "not a list"}')

    with pytest.raises(ValueError, match="JSON array"):
        storage.import_from_file(import_file)
