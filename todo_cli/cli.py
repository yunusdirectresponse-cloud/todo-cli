from datetime import datetime
from pathlib import Path
from typing import List, Optional
import typer
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.table import Table
from rich.text import Text

from todo_cli import __version__
from todo_cli.models import Priority, Status, TodoItem
from todo_cli.storage import TodoStorage
from todo_cli.settings import load_settings, save_settings

# Initialize Typer app and Rich console
app = typer.Typer(
    name="todo-cli",
    help="✨ Modern, feature-rich CLI Todo Application built with Typer and Rich. ✨",
    rich_markup_mode="rich",
)
console = Console()
storage = TodoStorage()
settings = load_settings()


def format_date(iso_str: str) -> str:
    """Format an ISO date string into a friendly, human-readable format."""
    if not iso_str:
        return "-"
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        return iso_str


def get_priority_weight(priority: Priority) -> int:
    """Helper to convert Priority into an integer weight for sorting."""
    if priority == Priority.HIGH:
        return 3
    elif priority == Priority.MEDIUM:
        return 2
    return 1


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False, "--version", "-v", help="Show the version of todo-cli and exit."
    ),
):
    """
    ✨ Welcome to todo-cli! A powerful, elegant task organizer. ✨
    """
    if version:
        console.print(
            Panel(
                f"🚀 [bold cyan]todo-cli[/bold cyan] version [bold green]{__version__}[/bold green]",
                border_style="cyan",
                box=box.ROUNDED,
            )
        )
        raise typer.Exit()

    if ctx.invoked_subcommand is None:
        console.print(
            Panel(
                "Welcome to [bold cyan]todo-cli[/bold cyan]! 🎉\n"
                "Keep track of your tasks directly from your favorite terminal.\n\n"
                "Type [bold green]todo --help[/bold green] to see all available commands.",
                title="✨ Main Menu ✨",
                border_style="magenta",
                box=box.ROUNDED,
            )
        )


@app.command(name="add")
def add_task(
    title: str = typer.Argument(..., help="The summary/title of the task"),
    description: str = typer.Option(
        "", "--desc", "-d", help="Optional detailed description"
    ),
    priority: Priority = typer.Option(
        Priority.MEDIUM, "--priority", "-p", help="Task priority"
    ),
    due: Optional[str] = typer.Option(
        None, "--due", "-u", help="Due date (e.g. YYYY-MM-DD)"
    ),
    tags: List[str] = typer.Option([], "--tag", "-t", help="Add tags to the task"),
):
    """
    ➕ Add a new task to your todo list.
    """
    try:
        item = storage.add_item(
            title=title,
            description=description,
            priority_str=priority.value,
            due_date=due,
        )
        item.tags = tags
        storage.update_item(item)
        console.print(
            Panel(
                f"🎯 [bold green]Success![/bold green] Added new task:\n\n"
                f"[bold]ID:[/bold] {item.id}\n"
                f"[bold]Title:[/bold] {item.title}\n"
                f"[bold]Priority:[/bold] [{item.priority.color}]{item.priority.value.upper()}[/{item.priority.color}]",
                title="Task Added",
                border_style="green",
                box=box.ROUNDED,
            )
        )
    except Exception as e:
        console.print(
            Panel(
                f"[red]Error adding task: {e}[/red]", title="Error", border_style="red"
            )
        )
        raise typer.Exit(code=1) from e


@app.command(name="search")
def search_tasks(
    query: str = typer.Argument(
        ..., help="Search query to filter tasks by title or description"
    )
):
    """
    🔍 Search for tasks by title or description.
    """
    items = storage.load_all()
    query = query.lower()
    matches = [
        item
        for item in items
        if query in item.title.lower() or query in item.description.lower()
    ]

    if not matches:
        console.print(
            Panel(
                f"🔍 [yellow]No tasks found matching query:[/yellow] '{query}'",
                border_style="yellow",
            )
        )
        return

    # Draw Table (reused logic from list, maybe refactor later)
    render_tasks(matches, title=f"🔍 Search Results for '{query}'")


@app.command(name="export")
def export_tasks(
    file_path: Path = typer.Argument(..., help="Path to export the JSON file to")
):
    """
    📤 Export all tasks to a JSON file.
    """
    try:
        storage.export_to_file(file_path)
        console.print(f"[bold green]✓[/bold green] Tasks exported to {file_path}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Failed to export: {e}")
        raise typer.Exit(code=1) from e


@app.command(name="import")
def import_tasks(
    file_path: Path = typer.Argument(..., help="Path to import the JSON file from")
):
    """
    📥 Import tasks from a JSON file.
    """
    try:
        storage.import_from_file(file_path)
        console.print(f"[bold green]✓[/bold green] Tasks imported from {file_path}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Failed to import: {e}")
        raise typer.Exit(code=1) from e


def render_tasks(items: List[TodoItem], title: str = "📝 My Todo List"):
    """Renders tasks adaptively based on terminal width and settings."""
    if console.width < 60 or settings.get("compact_mode", False):
        # Render as cards for narrow terminals or compact mode
        for item in items:
            console.print(
                Panel(
                    f"[bold]Title:[/bold] {item.title}\n"
                    f"[bold]Priority:[/bold] [{item.priority.color}]{item.priority.value.upper()}[/{item.priority.color}]\n"
                    f"[bold]Status:[/bold] [{item.status.color}]{item.status.display_name}[/{item.status.color}]",
                    title=f"#{item.id}",
                    border_style="cyan",
                )
            )
    else:
        # Render as table
        table = Table(
            title=f"📝 [bold magenta]{title}[/bold magenta]",
            box=box.ROUNDED,
            header_style="bold magenta",
            border_style="bright_blue",
            show_lines=True,
            expand=True,
        )
        table.add_column("ID", justify="center", style="bold dim", width=5)
        table.add_column("Title", style="bold")
        table.add_column("Priority", justify="center")
        table.add_column("Status", justify="center")
        table.add_column("Due Date", justify="center")

        for item in items:
            p_text = Text(
                item.priority.value.upper(), style=f"bold {item.priority.color}"
            )
            s_text = Text(item.status.display_name, style=f"bold {item.status.color}")
            due_val = item.due_date if item.due_date else "-"

            table.add_row(str(item.id), item.title, p_text, s_text, due_val)

        console.print(table)


@app.command(name="list")
def list_tasks(
    status: Optional[Status] = typer.Option(
        None, "--status", "-s", help="Filter tasks by status"
    ),
    priority: Optional[Priority] = typer.Option(
        None, "--priority", "-p", help="Filter tasks by priority"
    ),
    sort_by: str = typer.Option(
        "id",
        "--sort-by",
        "-o",
        help="Sort tasks by: id, priority, status, created, due",
    ),
):
    """
    📋 Display tasks in a beautifully styled table.
    """
    items = storage.load_all()
    if not items:
        console.print(
            Panel(
                "📂 [yellow]Your todo list is currently empty![/yellow]\n\n"
                "Get started by adding a task:\n"
                '  [bold green]todo add "My first task"[/bold green]',
                title="Empty List",
                border_style="yellow",
                box=box.ROUNDED,
            )
        )
        return

    # Filtering
    if status:
        items = [item for item in items if item.status == status]
    if priority:
        items = [item for item in items if item.priority == priority]

    # Sorting
    sort_key = sort_by.lower()
    if sort_key == "priority":
        items.sort(key=lambda x: get_priority_weight(x.priority), reverse=True)
    elif sort_key == "status":
        items.sort(key=lambda x: x.status.value)
    elif sort_key == "created":
        items.sort(key=lambda x: x.created_at)
    elif sort_key == "due":
        items.sort(key=lambda x: x.due_date or "9999-12-31")
    else:  # default sorting by ID
        items.sort(key=lambda x: x.id)

    # Draw Table
    render_tasks(items)


@app.command(name="update")
def update_task(
    item_id: int = typer.Argument(..., help="The ID of the task to update"),
    title: Optional[str] = typer.Option(
        None, "--title", "-t", help="New title for the task"
    ),
    description: Optional[str] = typer.Option(
        None, "--desc", "-d", help="New description"
    ),
    priority: Optional[Priority] = typer.Option(
        None, "--priority", "-p", help="New priority level"
    ),
    status: Optional[Status] = typer.Option(
        None, "--status", "-s", help="New status level"
    ),
    due: Optional[str] = typer.Option(None, "--due", "-u", help="New due date"),
    tags: Optional[List[str]] = typer.Option(None, "--tag", "-g", help="Update tags"),
):
    """
    ✏️ Edit and update properties of an existing task.
    """
    item = storage.get_item_by_id(item_id)
    if not item:
        console.print(
            Panel(
                f"❌ [bold red]Error:[/bold red] Task with ID [yellow]{item_id}[/yellow] not found.",
                border_style="red",
            )
        )
        raise typer.Exit(code=1)

    changes = []
    if title is not None:
        item.title = title
        changes.append("Title")
    if description is not None:
        item.description = description
        changes.append("Description")
    if priority is not None:
        item.priority = priority
        changes.append("Priority")
    if status is not None:
        item.status = status
        changes.append("Status")
    if due is not None:
        item.due_date = due if due else None
        changes.append("Due Date")
    if tags is not None:
        item.tags = tags
        changes.append("Tags")

    if not changes:
        console.print(
            "[yellow]No modifications requested. Task remains unchanged.[/yellow]"
        )
        return

    storage.update_item(item)
    console.print(
        Panel(
            f"✅ [bold green]Success![/bold green] Task [yellow]{item_id}[/yellow] updated.\n\n"
            f"[bold]Modified Fields:[/bold] {', '.join(changes)}\n"
            f"[bold]New Status:[/bold] [{item.status.color}]{item.status.display_name}[/{item.status.color}]",
            title="Task Updated",
            border_style="green",
            box=box.ROUNDED,
        )
    )


@app.command(name="complete")
def complete_tasks(
    item_ids: List[int] = typer.Argument(
        ..., help="One or more task IDs to mark as completed"
    )
):
    """
    ✅ Complete one or multiple tasks quickly.
    """
    success_ids = []
    failed_ids = []

    for item_id in item_ids:
        item = storage.get_item_by_id(item_id)
        if item:
            item.status = Status.COMPLETED
            storage.update_item(item)
            success_ids.append(item_id)
        else:
            failed_ids.append(item_id)

    if success_ids:
        console.print(
            f"[bold green]✓[/bold green] Completed task(s): {', '.join(map(str, success_ids))}"
        )
    if failed_ids:
        console.print(
            f"[bold red]✗[/bold red] Task(s) not found: {', '.join(map(str, failed_ids))}"
        )


@app.command(name="start")
def start_task(
    item_id: int = typer.Argument(..., help="The ID of the task to mark as In Progress")
):
    """
    🚀 Mark a task as "In Progress".
    """
    item = storage.get_item_by_id(item_id)
    if not item:
        console.print(
            Panel(
                f"❌ [bold red]Error:[/bold red] Task with ID [yellow]{item_id}[/yellow] not found.",
                border_style="red",
            )
        )
        raise typer.Exit(code=1)

    item.status = Status.IN_PROGRESS
    storage.update_item(item)
    console.print(
        Panel(
            f"🚀 Task [bold yellow]#{item_id}[/bold yellow] is now [bold blue]In Progress[/bold blue]!\n\n"
            f"[bold]Title:[/bold] {item.title}",
            border_style="blue",
            box=box.ROUNDED,
        )
    )


@app.command(name="delete")
def delete_task(
    item_id: int = typer.Argument(..., help="The ID of the task to delete"),
    force: bool = typer.Option(
        False, "--force", "-f", help="Delete without asking for confirmation"
    ),
):
    """
    🗑️ Remove a task permanently.
    """
    item = storage.get_item_by_id(item_id)
    if not item:
        console.print(
            Panel(
                f"❌ [bold red]Error:[/bold red] Task with ID [yellow]{item_id}[/yellow] not found.",
                border_style="red",
            )
        )
        raise typer.Exit(code=1)

    if not force:
        confirm = Confirm.ask(
            f"Are you sure you want to delete task [bold red]#{item_id}[/bold red] ([italic]{item.title}[/italic])?",
            default=False,
        )
        if not confirm:
            console.print("[yellow]Deletion cancelled.[/yellow]")
            return

    if storage.delete_item(item_id):
        console.print(
            f"[bold green]✓[/bold green] Task [bold red]#{item_id}[/bold red] deleted successfully."
        )
    else:
        console.print("[bold red]✗[/bold red] Failed to delete task.")


@app.command(name="clear")
def clear_all(
    force: bool = typer.Option(
        False, "--force", "-f", help="Clear all without prompting"
    )
):
    """
    💥 Remove ALL tasks permanently. Danger Zone!
    """
    items = storage.load_all()
    if not items:
        console.print("[yellow]There are no tasks to clear.[/yellow]")
        return

    if not force:
        confirm = Confirm.ask(
            "⚠️  [bold red]WARNING:[/bold red] This will permanently delete ALL [bold yellow]"
            f"{len(items)}[/bold yellow] tasks. Continue?",
            default=False,
        )
        if not confirm:
            console.print("[yellow]Action cancelled.[/yellow]")
            return

    storage.save_all([])
    console.print(
        "[bold green]💥 All tasks have been cleared successfully![/bold green]"
    )


@app.command(name="settings")
def show_settings(
    compact: Optional[bool] = typer.Option(
        None, "--compact/--no-compact", help="Set compact mode"
    )
):
    """
    ⚙️  Manage application settings.
    """
    if compact is not None:
        settings["compact_mode"] = compact
        save_settings(settings)
        console.print(
            f"[bold green]✓[/bold green] Settings updated: compact_mode={compact}"
        )
        return

    console.print(
        Panel(
            f"[bold]Current Settings:[/bold]\n"
            f"  Compact Mode: {settings.get('compact_mode', False)}\n"
            f"  Theme: {settings.get('theme', 'default')}",
            title="⚙️  Settings",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )


@app.command(name="stats")
def show_stats():
    """
    📊 Display styled metrics and graphical stats of your todo list.
    """
    items = storage.load_all()
    if not items:
        console.print(
            Panel(
                "📊 [yellow]No tasks found to generate statistics![/yellow]",
                border_style="yellow",
            )
        )
        return

    total = len(items)
    pending = sum(1 for x in items if x.status == Status.PENDING)
    in_progress = sum(1 for x in items if x.status == Status.IN_PROGRESS)
    completed = sum(1 for x in items if x.status == Status.COMPLETED)

    high = sum(1 for x in items if x.priority == Priority.HIGH)
    med = sum(1 for x in items if x.priority == Priority.MEDIUM)
    low = sum(1 for x in items if x.priority == Priority.LOW)

    pct_complete = (completed / total) * 100 if total > 0 else 0

    # Draw simple visual bar charts
    def draw_bar(count: int, total_val: int, color_style: str) -> str:
        if total_val == 0:
            return ""
        blocks = int((count / total_val) * 20)
        return (
            f"[{color_style}]"
            + "█" * blocks
            + "░" * (20 - blocks)
            + f"[/{color_style}] ({count})"
        )

    stats_content = (
        f"[bold]Total Tasks:[/bold] {total}\n\n"
        f"[bold]Status Distribution:[/bold]\n"
        f"  Pending:     {draw_bar(pending, total, 'cyan')}\n"
        f"  In Progress: {draw_bar(in_progress, total, 'blue')}\n"
        f"  Completed:   {draw_bar(completed, total, 'green')}\n\n"
        f"[bold]Priority Breakdown:[/bold]\n"
        f"  High:        {draw_bar(high, total, 'red')}\n"
        f"  Medium:      {draw_bar(med, total, 'yellow')}\n"
        f"  Low:         {draw_bar(low, total, 'green')}\n\n"
        f"[bold]Completion Ratio:[/bold] [bold green]{pct_complete:.1f}%[/bold green] finished."
    )

    console.print(
        Panel(
            stats_content,
            title="📊 Todo Analytics 📊",
            border_style="magenta",
            box=box.ROUNDED,
        )
    )
