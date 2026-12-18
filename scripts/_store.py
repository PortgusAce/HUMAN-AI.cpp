"""Validate the shared task graph, resolve dependencies and serialize writes."""

import json
import os
import sys
from contextlib import contextmanager
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import NamedTuple

from jsonschema import ValidationError, validate

schema = Path(__file__).resolve().parents[1] / "schemas" / "tasks.schema.json"
SESSION_ID = os.getenv("CODEX_THREAD_ID") or os.getenv("CODEX_SESSION_ID")


def read_tasks(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        sys.exit(str(error))

    validate_tasks(data)
    return data


def validate_tasks(data):
    try:
        validate(data, json.loads(schema.read_text(encoding="utf-8")))
    except ValidationError as error:
        sys.exit(f"{error.json_path}: {error.message}")

    ids = set()
    for i, node in enumerate(data["nodes"]):
        if node["id"] in ids:
            sys.exit(f"nodes[{i}].id: duplicate task {node['id']}")
        ids.add(node["id"])

    graph = TopologicalSorter()
    seen = set()
    for i, edge in enumerate(data["edges"]):
        for end in ("from", "to"):
            if edge[end] not in ids:
                sys.exit(f"edges[{i}].{end}: unknown task {edge[end]}")
        a, b, kind = edge["from"], edge["to"], edge["type"]
        if a == b:
            sys.exit(f"edges[{i}]: task {a} cannot link to itself")
        if kind == "relates_to" and a > b:
            a, b = b, a
        if (a, b, kind) in seen:
            sys.exit(f"edges[{i}]: duplicate edge {a} {kind} {b}")
        seen.add((a, b, kind))
        if kind == "requires":
            graph.add(a, b)

    try:
        graph.prepare()
    except CycleError as error:
        sys.exit("Dependency cycle: " + " -> ".join(reversed(error.args[1])))


def owned(nodes, key, session):
    if not isinstance(key, str) or key not in nodes:
        sys.exit(f"Unknown task {key}. Check the ID.")
    node = nodes[key]
    if node.get("session_id") and node["session_id"] != session:
        sys.exit(f"Another session has claimed {key}. Arrange a handoff first.")
    return node


class Dependencies(NamedTuple):
    rank: int
    blocked: list[str]
    inherited: set[str]
    pending: set[str]


def dependencies(data):
    """Compute dependency state for claims, delivery, rechecks and graph rendering."""
    nodes = {n["id"]: n for n in data["nodes"]}
    requires = {key: [] for key in nodes}
    for edge in data["edges"]:
        if edge["type"] == "requires":
            requires[edge["from"]].append(edge["to"])
    result = {}
    for key in TopologicalSorter(requires).static_order():
        parents = requires[key]
        blocked = [p for p in parents if result[p].blocked or nodes[p]["status"] not in {"implemented", "accepted"}]
        inherited = {c for p in parents for c in result[p].pending}
        rank = max((result[p].rank + 1 for p in parents), default=0)
        result[key] = Dependencies(rank, blocked, inherited, inherited.union(nodes[key].get("pending_changes", [])))
    return result


@contextmanager
def edit_tasks(path, create=False):
    """Acquire the shared write lock before reading the graph for claims or changes."""
    path = path.resolve()
    if create:
        path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(f".{path.name}.claim")
    try:
        lock.mkdir()
    except FileExistsError:
        sys.exit(f"A task graph update is in progress or was interrupted. Check {lock} before retrying.")
    pending = lock / path.name
    try:
        data = {"nodes": [], "edges": []} if create and not path.exists() else read_tasks(path)
        yield data
        validate_tasks(data)
        with pending.open("w", encoding="utf-8", newline="\n") as output:
            json.dump(data, output, ensure_ascii=False, indent=2)
            output.write("\n")
        pending.replace(path)
        # A derived view must not undo a committed edit or roll back its change record.
        view = path.with_suffix(".html")
        if view.is_file():
            from _graph import refresh_graph
            try:
                refresh_graph(data, view)
            except (OSError, ValueError) as error:
                print(f"Tasks saved, but {view} could not be refreshed. Export it again. {error}", file=sys.stderr)
    finally:
        pending.unlink(missing_ok=True)
        lock.rmdir()
