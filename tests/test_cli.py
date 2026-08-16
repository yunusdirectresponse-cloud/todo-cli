import pytest
from typer.testing import CliRunner
from todo_cli.cli import app, storage


@pytest.fixture(autouse=True)
def mock_storage(tmp_path):
    storage_file = tmp_path / "test_todos.json"
    storage.file_path = storage_file


runner = CliRunner()


def test_app_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "version" in result.stdout


def test_add_task_cli():
    result = runner.invoke(app, ["add", "New CLI Task"])
    assert result.exit_code == 0
    assert "Success" in result.stdout
    assert "New CLI Task" in result.stdout


def test_list_tasks_cli():
    # Adding a task first
    runner.invoke(app, ["add", "List Task"])

    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0

    # Check for parts of the title as they may be separated by table formatting
    assert "List" in result.stdout
    assert "Task" in result.stdout


def test_update_task_supports_title_and_tags():
    runner.invoke(app, ["add", "Original"])

    result = runner.invoke(
        app, ["update", "1", "--title", "Renamed", "--tag", "release"]
    )

    assert result.exit_code == 0
    assert "Title, Tags" in result.stdout
    assert storage.get_item_by_id(1).title == "Renamed"
    assert storage.get_item_by_id(1).tags == ["release"]


def test_export_and_import_errors_return_nonzero(tmp_path):
    export_result = runner.invoke(
        app, ["export", str(tmp_path / "missing" / "export.json")]
    )
    import_result = runner.invoke(app, ["import", str(tmp_path / "missing.json")])

    assert export_result.exit_code == 1
    assert import_result.exit_code == 1
