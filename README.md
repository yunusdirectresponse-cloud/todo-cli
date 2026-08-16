# todo-cli

`todo-cli` is a local-first todo manager for the terminal. It stores tasks as
JSON in `~/.todo-cli/todos.json` and provides a readable Rich interface for
planning, tracking, and reviewing work.

![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)

## Features

- Add tasks with descriptions, priorities, due dates, and tags.
- List, search, filter, and sort tasks.
- Track pending, in-progress, and completed work.
- Export and import tasks as JSON.
- View progress and priority analytics with `stats`.
- Adapt the list display for narrow terminals with compact mode.

## Installation

Requires Python 3.13 or newer. With [uv](https://docs.astral.sh/uv/):

```bash
uv tool install git+https://github.com/yunusdirectresponse-cloud/todo-cli.git
```

For a local checkout:

```bash
uv sync
uv run todo --help
```

The installed command is `todo`.

## Quick start

```bash
todo add "Implement release checklist" --priority high --due 2026-08-20 --tag coding
todo add "Review Python concurrency notes" --priority medium --tag study
todo start 1
todo complete 2
todo list --sort-by priority
todo search "release"
todo stats
```

Useful commands:

```text
todo add TITLE [--desc TEXT] [--priority low|medium|high] [--due DATE] [--tag TAG]
todo list [--status pending|in_progress|completed] [--priority LEVEL] [--sort-by id|priority|status|created|due]
todo update ID [--title TEXT] [--desc TEXT] [--priority LEVEL] [--status STATUS] [--due DATE] [--tag TAG]
todo start ID
todo complete ID [ID ...]
todo delete ID [--force]
todo clear [--force]
todo export PATH
todo import PATH
todo settings [--compact | --no-compact]
```

Run `todo COMMAND --help` for complete command options. Dates are stored as
the text supplied to `--due` and displayed in the task list.

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
uv run black --check .
uv build
```

The test suite uses temporary storage. A manual demo writes to your normal
`~/.todo-cli` data file, so use `todo clear --force` afterward if appropriate.
The verified demo flow is: add several tasks with different priorities and due
dates, `start` one, `complete` another, then run `list`, `search`, `stats`,
`update`, and `export`.

## Screenshots

No screenshots are checked in yet. To create real README screenshots, run the
quick-start commands in a clean Termux session and capture terminal output for
`todo --help`, `todo add`, `todo list`, and `todo stats`. Do not use output from
another environment or include personal paths or data.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
Bug reports and feature requests can be opened on [GitHub Issues](https://github.com/yunusdirectresponse-cloud/todo-cli/issues).

## License

MIT. See [LICENSE](LICENSE).
