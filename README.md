# DevFlow Toolkit

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Lightweight open-source toolkit for automating routine developer workflows.

## Features
- Fast CLI interface
- Easy configuration
- Zero external dependencies

## Installation
```bash
git clone https://github.com/dagijiest-cmyk/now.git
cd now
```

## Export tasks

Run either command in the directory containing `tasks.json`. Omit the
redirection to print the report to the terminal.

```bash
python main.py export --format markdown > tasks.md
python main.py export --format csv > tasks.csv
```

Both formats list `id`, `title`, `status`, and `created_at` in stored task order,
including completed tasks. An empty or missing task file produces only the
table header. Export never writes to the task file.

Markdown escapes formatting characters and shows line breaks as `<br>`.
CSV quotes fields and preserves the original titles. If you use a spreadsheet,
import the title column as text.
