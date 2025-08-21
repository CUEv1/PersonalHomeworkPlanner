#!/usr/bin/env python3
"""Simple command-line homework planner.

This script allows you to add, list, complete, and delete homework tasks.
Tasks are stored in a local JSON file to persist between runs.
If run without any subcommands, an interactive menu is displayed.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List
import textwrap

DATA_FILE = Path("data/tasks.json")


@dataclass
class Task:
    """Representation of a homework task."""
    id: int
    subject: str
    description: str
    due_date: str  # Stored in ISO format (YYYY-MM-DD)
    completed: bool = False


def load_tasks() -> List[Task]:
    """Load tasks from the JSON data file."""
    if DATA_FILE.exists():
        with DATA_FILE.open("r", encoding="utf-8") as f:
            raw = json.load(f)
            return [Task(**item) for item in raw]
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    return []


def save_tasks(tasks: List[Task]) -> None:
    """Save tasks to the JSON data file."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump([asdict(t) for t in tasks], f, indent=2)


def generate_id(tasks: List[Task]) -> int:
    """Generate the next task id."""
    return max((t.id for t in tasks), default=0) + 1


def parse_date(date_str: str) -> str:
    """Validate and format a date string."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date().isoformat()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid date: {date_str}") from exc


def add_task(args: argparse.Namespace) -> None:
    tasks = load_tasks()
    task = Task(
        id=generate_id(tasks),
        subject=args.subject,
        description=args.description,
        due_date=parse_date(args.due),
    )
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task {task.id}: {task.subject} due {task.due_date}")


def list_tasks(_args: argparse.Namespace) -> None:
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        status = "✓" if t.completed else " "
        print(f"{t.id:3} [{status}] {t.subject} - {t.description} (due {t.due_date})")


def complete_task(args: argparse.Namespace) -> None:
    tasks = load_tasks()
    for t in tasks:
        if t.id == args.id:
            t.completed = True
            save_tasks(tasks)
            print(f"Marked task {args.id} as completed.")
            return
    print(f"Task {args.id} not found.")


def delete_task(args: argparse.Namespace) -> None:
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t.id != args.id]
    if len(new_tasks) == len(tasks):
        print(f"Task {args.id} not found.")
        return
    save_tasks(new_tasks)
    print(f"Deleted task {args.id}.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple homework planner")
    sub = parser.add_subparsers(dest="command")

    add_p = sub.add_parser("add", help="Add a new task")
    add_p.add_argument("--subject", required=True, help="Subject name")
    add_p.add_argument("--description", required=True, help="Task description")
    add_p.add_argument("--due", required=True, help="Due date (YYYY-MM-DD)")
    add_p.set_defaults(func=add_task)

    list_p = sub.add_parser("list", help="List all tasks")
    list_p.set_defaults(func=list_tasks)

    comp_p = sub.add_parser("complete", help="Mark a task as completed")
    comp_p.add_argument("id", type=int, help="ID of the task")
    comp_p.set_defaults(func=complete_task)

    del_p = sub.add_parser("delete", help="Delete a task")
    del_p.add_argument("id", type=int, help="ID of the task")
    del_p.set_defaults(func=delete_task)

    return parser


def interactive_menu(parser: argparse.ArgumentParser) -> None:
    """Provide an interactive text menu if no arguments are supplied."""
    while True:
        print(
            textwrap.dedent(
                """
                Homework Planner
                =================
                1. Add task
                2. List tasks
                3. Complete task
                4. Delete task
                5. Exit
                """
            )
        )
        choice = input("Choose an option: ").strip()
        if choice == "1":
            subject = input("Subject: ")
            description = input("Description: ")
            due = input("Due date (YYYY-MM-DD): ")
            try:
                add_task(argparse.Namespace(subject=subject, description=description, due=due))
            except argparse.ArgumentTypeError as exc:
                print(exc)
        elif choice == "2":
            list_tasks(argparse.Namespace())
        elif choice == "3":
            try:
                task_id = int(input("Task ID to complete: "))
                complete_task(argparse.Namespace(id=task_id))
            except ValueError:
                print("Invalid ID")
        elif choice == "4":
            try:
                task_id = int(input("Task ID to delete: "))
                delete_task(argparse.Namespace(id=task_id))
            except ValueError:
                print("Invalid ID")
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        interactive_menu(parser)


if __name__ == "__main__":
    main()
