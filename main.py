import argparse
import csv
import html
import json
import sys
from datetime import datetime
from pathlib import Path

DATA_FILE = Path("tasks.json")


def load_tasks():
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_tasks(tasks):
    DATA_FILE.write_text(
        json.dumps(tasks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def add_task(title: str):
    tasks = load_tasks()
    task = {
        "id": len(tasks) + 1,
        "title": title,
        "status": "open",
        "created_at": datetime.utcnow().isoformat(),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task #{task['id']}: {title}")


def list_tasks():
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        marker = "[x]" if t["status"] == "done" else "[ ]"
        print(f"{t['id']:>3} {marker} {t['title']}")


def markdown_cell(value):
    text = html.escape(str(value), quote=False)
    for char in "\\|*_`~[]":
        text = text.replace(char, "\\" + char)
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")


def export_tasks(output_format: str):
    columns = ("id", "title", "status", "created_at")
    tasks = load_tasks()
    if output_format == "csv":
        writer = csv.DictWriter(
            sys.stdout, fieldnames=columns, extrasaction="ignore",
            lineterminator="\n", quoting=csv.QUOTE_ALL,
        )
        writer.writeheader()
        writer.writerows(tasks)
        return

    print("| " + " | ".join(columns) + " |")
    print("| " + " | ".join(["---"] * len(columns)) + " |")
    for task in tasks:
        cells = (markdown_cell(task[column]) for column in columns)
        print("| " + " | ".join(cells) + " |")


def complete_task(task_id: int):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = "done"
            save_tasks(tasks)
            print(f"Completed task #{task_id}")
            return
    print(f"Task #{task_id} not found.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="devflow",
        description="Lightweight CLI toolkit for managing developer tasks.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", type=str)

    sub.add_parser("list", help="List all tasks")

    p_export = sub.add_parser("export", help="Write all tasks to standard output")
    p_export.add_argument("--format", choices=("markdown", "csv"), required=True)

    p_done = sub.add_parser("done", help="Mark a task as completed")
    p_done.add_argument("id", type=int)

    args = parser.parse_args()

    if args.command == "add":
        add_task(args.title)
    elif args.command == "list":
        list_tasks()
    elif args.command == "export":
        export_tasks(args.format)
    elif args.command == "done":
        complete_task(args.id)


if __name__ == "__main__":
    main()
