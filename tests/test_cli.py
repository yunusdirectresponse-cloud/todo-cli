import pytest
from typer.testing import CliRunner
from todo_cli.cli import app, storage
from pathlib import Path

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

import re

def test_list_tasks_cli():
    # Adding a task first
    runner.invoke(app, ["add", "List Task"])
    
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    
    # Check for parts of the title as they may be separated by table formatting
    assert "List" in result.stdout
    assert "Task" in result.stdout
