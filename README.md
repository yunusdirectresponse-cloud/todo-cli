# # 🤖 To-do CLI

A modern, feature-rich command-line todo manager built with Python, Typer, Rich and uv.

![Python](https://img.shields.io/badge/python-3.13+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![CI](https://github.com/yourusername/todo/actions/workflows/ci.yml/badge.svg)
![Version](https://img.shields.io/github/v/release/yourusername/todo)
![Repo Size](https://img.shields.io/github/repo-size/yourusername/todo)
![Last Commit](https://img.shields.io/github/last-commit/yourusername/todo)

A polished, professional, and feature-rich CLI Todo application for your terminal.

---

> **"Organize your life from your terminal, effortlessly."**

---

## 📸 Demo
*(Placeholder: Add screenshots of table and card views here)*

## ✨ Features
- 📋 **Adaptive Layout:** Tables on wide screens, Cards on narrow/mobile terminals.
- ⚡ **Lightning Fast:** Built with performance in mind.
- 🏷️ **Tags & Priority:** Organize tasks with tags and priority levels.
- 🔍 **Search & Filter:** Find tasks in seconds.
- 📊 **Analytics:** See your progress with stats.
- 📥 **Import/Export:** Data portability with JSON.
- ⚙️ **Settings:** Customizable experience.

## 🚀 Installation

```bash
# Using pipx
pipx install .

# Using uv
uv tool install .
```

## ⚡ Quick Start

```bash
# Add a task
todo add "Buy groceries" --priority high --tag shopping

# View tasks
todo list

# Search
todo search "groceries"
```

## 🏗️ Project Structure
```text
todo/
├── .github/          # CI and Templates
├── todo_cli/         # Source code
├── tests/            # Unit tests
├── pyproject.toml    # Dependencies and config
└── README.md
```

## 🛠️ Development
```bash
# Install dependencies
uv sync

# Run tests
uv run pytest

# Lint and format
uv run ruff check .
uv run black .
```

## 🤝 Contributing
Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📄 License
MIT © [Your Name]

## 👤 Author
- Your Name ([@yourusername](https://github.com/yourusername))
