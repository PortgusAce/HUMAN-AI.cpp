# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema", "pyyaml"]
# ///
"""Append internal change records by topic and sync affected tasks."""

import argparse
import json
import re
import sys
from contextlib import nullcontext
from datetime import date
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from _store import SESSION_ID, dependencies, edit_tasks, owned, read_tasks

schema = Path(__file__).resolve().parents[1] / "schemas" / "changes.schema.json"
validator = Draft202012Validator(json.loads(schema.read_text(encoding="utf-8")), format_checker=FormatChecker())


class Loader(yaml.SafeLoader):
    """Keep unquoted dates as strings for schema validation."""


Loader.add_constructor("tag:yaml.org,2002:timestamp", Loader.construct_scalar)


def checked(text, source):
    try:
        entries = yaml.load(text, Loader=Loader)
        validator.validate(entries)
        return entries
    except ValidationError as error:
        sys.exit(f"{source} {error.json_path}: {error.message}")
    except (ValueError, yaml.YAMLError) as error:
        sys.exit(f"{source}: {error}")


def read_changes(directory: Path) -> list[dict]:
    entries = []
    sources = {}
    try:
        for path in sorted(directory.iterdir()):
            if path.suffix.lower() not in {".yaml", ".yml"} or not path.is_file():
                continue
            for item in checked(path.read_text(encoding="utf-8-sig"), path):
                key = item["id"]
                if key in sources:
                    sys.exit(f"Duplicate change ID {key} in {sources[key]} and {path}")
                sources[key] = path
                entries.append(item)
    except (OSError, UnicodeError) as error:
        sys.exit(str(error))
    return entries


def mark(data, change, tasks):
    nodes = {n["id"]: n for n in data["nodes"]}
    for key in tasks:
        if key not in nodes:
            sys.exit(f"Unknown task {key}")
        pending = nodes[key].setdefault("pending_changes", [])
        if change not in pending:
            pending.append(change)


def record(args):
    path = args.path.resolve()
    if path.suffix.lower() not in {".yaml", ".yml"}:
        sys.exit("Specify a topic file such as docs/changes/theme.yaml")
    if bool(args.tasks) != bool(args.mark):
        sys.exit("Provide both --tasks and --mark to sync tasks")
    if args.data.startswith("@"):
        item = yaml.load(Path(args.data[1:]).read_text(encoding="utf-8-sig"), Loader=Loader)
    else:
        item = json.loads(args.data)
    if isinstance(item, list) and len(item) == 1:
        item = item[0]
    if not isinstance(item, dict):
        sys.exit("--data requires a single change record")

    path.parent.mkdir(parents=True, exist_ok=True)
    # All topics share one ID sequence. Hold the same lock for allocation and writing.
    lock = path.parent / ".changes.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        sys.exit(f"A change record write is in progress or was interrupted. Check {lock} before retrying.")
    stage = lock / "pending"
    try:
        entries = read_changes(path.parent)
        ids = {row["id"] for row in entries}
        next_id = max((int(key[1:]) for key in ids), default=0) + 1
        row = {"id": f"C{next_id:03}", "date": date.today().isoformat(), **item}
        text = yaml.safe_dump([row], allow_unicode=True, sort_keys=False)
        original = path.read_bytes() if path.exists() else None
        old = (original or b"").decode("utf-8-sig")
        if old:
            # Append to block lists to preserve existing text and comments.
            if old.lstrip().startswith("["):
                text = yaml.safe_dump(yaml.load(old, Loader=Loader) + [row], allow_unicode=True, sort_keys=False)
            else:
                text = old + ("" if old.endswith("\n") else "\n") + text
        checked(text, path)
        if row["id"] in ids:
            sys.exit(f"Change ID {row['id']} already exists")

        stage.write_text(text, encoding="utf-8", newline="\n")
        written = False
        try:
            with edit_tasks(args.tasks) if args.tasks else nullcontext() as data:
                if args.tasks:
                    mark(data, row["id"], args.mark)
                stage.replace(path)
                written = True
        except BaseException:
            # Undo the append if saving the task graph fails.
            if written:
                if original is None:
                    path.unlink()
                else:
                    stage.write_bytes(original)
                    stage.replace(path)
            raise
    finally:
        stage.unlink(missing_ok=True)
        lock.rmdir()
    print(row["id"])


def sync(args):
    if args.mark:
        with edit_tasks(args.path) as data:
            mark(data, args.mark[0], args.mark[1:])
        return
    if not args.resolve:
        data = read_tasks(args.path)
        deps = dependencies(data)
        for node in data["nodes"]:
            key = node["id"]
            if deps[key].pending:
                direct = set(node.get("pending_changes", []))
                print(key, node["owner"] or "-", node["status"],
                      "Direct", *sorted(direct or {"-"}), "Inherited", *sorted(deps[key].inherited or {"-"}))
        return

    change, *tasks = args.resolve
    with edit_tasks(args.path) as data:
        nodes = {n["id"]: n for n in data["nodes"]}
        for key in dict.fromkeys(tasks):
            node = owned(nodes, key, args.session_id)
            pending = node.get("pending_changes", [])
            if change not in pending:
                sys.exit(f"{key} is not directly marked with {change}. Check its prerequisites.")
            delivered = node["status"] in {"implemented", "accepted"}
            if delivered and not (args.verified or args.reopen):
                sys.exit(f"{key} has been delivered. Use --verified after a successful recheck or --reopen to return it to the backlog.")
            if not delivered and (args.verified or args.reopen):
                sys.exit(f"{key} has not been delivered. Use --resolve alone.")
            if args.reopen:
                node.update(status="backlog", session_id=None)
                node.pop("result", None)
            elif args.result is not None:
                node["result"] = f"{date.today()} {node['status']} · {args.result.strip()}"
            pending.remove(change)
            if not pending:
                del node["pending_changes"]
        if args.verified:
            deps = dependencies(data)
            for key in tasks:
                if deps[key].blocked or deps[key].inherited:
                    sys.exit(f"{key} has unmet prerequisites or inherited pending changes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("record", help="Append a change to a topic file")
    add.add_argument("path", type=Path, metavar="topic.yaml")
    add.add_argument("--data", required=True, help="One JSON record or @path to a YAML or JSON file")
    add.add_argument("--tasks", type=Path, metavar="tasks.json")
    add.add_argument("--mark", nargs="+", metavar="TASK")
    query = commands.add_parser("list", help="List matching changes")
    query.add_argument("path", type=Path, metavar="directory")
    query.add_argument("--id")
    query.add_argument("--owner")
    query.add_argument("--target")
    update = commands.add_parser("sync", help="List, mark or resolve pending changes in the task graph")
    update.add_argument("path", type=Path, metavar="tasks.json")
    update.add_argument("--session-id", default=SESSION_ID, help="Only the session that claimed a task in progress can resolve its changes")
    action = update.add_mutually_exclusive_group()
    action.add_argument("--mark", nargs="+", metavar="ID", help="Change ID followed by one or more task IDs")
    action.add_argument("--resolve", nargs="+", metavar="ID", help="Change ID followed by one or more task IDs")
    outcome = update.add_mutually_exclusive_group()
    outcome.add_argument("--verified", action="store_true", help="Confirm a successful recheck")
    outcome.add_argument("--reopen", action="store_true", help="Return the task to the backlog for rework")
    update.add_argument("--result", help="Use with --verified to replace the current result and verification evidence")
    args = parser.parse_args()
    if args.command == "record":
        record(args)
    elif args.command == "list":
        rows = [row for row in read_changes(args.path)
                if (not args.id or args.id == row["id"])
                and (not args.owner or args.owner == row["owner"])
                and (not args.target or any(c["target"] == args.target for c in row["changes"]))]
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        operation = args.mark or args.resolve
        if operation and (len(operation) < 2 or not re.fullmatch(r"C[0-9]+", operation[0])):
            parser.error("Provide a change ID and task IDs, such as C001 T001")
        if (args.verified or args.reopen) and not args.resolve:
            parser.error("--verified and --reopen require --resolve")
        if args.result is not None and (not args.verified or not args.result.strip()):
            parser.error("--result requires --verified and a nonempty recheck result")
        sync(args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, yaml.YAMLError) as error:
        sys.exit(str(error))
