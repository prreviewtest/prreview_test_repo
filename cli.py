#!/usr/bin/env python3
"""Simple task manager CLI."""
import argparse
import sys
from models import Task
from storage import TaskStore


def cmd_add(store: TaskStore, args):
    task = Task(title=args.title, notes=args.notes)
    store.add(task)
    print(f"Added task {task.id}: {task.title}")


def cmd_list(store: TaskStore, args):
    tasks = store.list_all()
    if not tasks:
        print("No tasks.")
        return
    for t in tasks:
        status = "✓" if t.done else "·"
        print(f"[{status}] {t.id}  {t.title}")


def cmd_done(store: TaskStore, args):
    task = store.get(args.id)
    if task is None:
        print(f"Task {args.id} not found.", file=sys.stderr)
        sys.exit(1)
    task.done = True
    store.update(task)
    print(f"Marked {args.id} as done.")


def cmd_delete(store: TaskStore, args):
    store.delete(args.id)
    print(f"Deleted {args.id}.")


def main():
    parser = argparse.ArgumentParser(description="Manage tasks")
    parser.add_argument("--store", default="tasks.json")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Add a task")
    p_add.add_argument("title")
    p_add.add_argument("--notes", default=None)

    sub.add_parser("list", help="List tasks")

    p_done = sub.add_parser("done", help="Mark task done")
    p_done.add_argument("id")

    p_del = sub.add_parser("delete", help="Delete a task")
    p_del.add_argument("id")

    args = parser.parse_args()
    store = TaskStore(args.store)

    dispatch = {"add": cmd_add, "list": cmd_list, "done": cmd_done, "delete": cmd_delete}
    dispatch[args.cmd](store, args)


if __name__ == "__main__":
    main()
