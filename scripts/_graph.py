"""Refresh the matching HTML file after edits and keep separate exports as snapshots."""

import json
import re
from html import escape, unescape
from pathlib import Path
from tempfile import NamedTemporaryFile

from _store import dependencies, read_tasks


def managed_title(path):
    # Refresh only pages explicitly marked for automatic updates.
    with path.open("rb") as stream:
        header = stream.read(4096)
    match = re.search(rb'<title data-tasks="auto">([^<]*)</title>', header)
    return unescape(match[1].decode("utf-8")) if match else None


def export_graph(path, output=None, title=None):
    source = path.resolve()
    view = source.with_suffix(".html")
    output = output.parent.resolve() / output.name if output else view
    if output.suffix.lower() != ".html" or output.resolve() == source:
        raise SystemExit("Choose a separate .html file for the output.")
    auto = output == view
    if output.is_symlink():
        raise SystemExit("Specify the HTML file directly. Cannot overwrite a symbolic link.")
    if output.exists():
        previous = managed_title(output)
        if not auto or previous is None:
            raise SystemExit(f"File already exists at {output}. Choose another snapshot path.")
        title = title or previous
    render_graph(read_tasks(source), output, title or source.stem, auto)
    print(output)


def refresh_graph(data, output):
    if not output.is_symlink() and (title := managed_title(output)) is not None:
        render_graph(data, output, title, True)


def render_graph(data, output, title, auto):
    deps = dependencies(data)

    # Only include fields intended for the viewer. Exclude session IDs and internal change IDs.
    fields = ("id", "title", "status", "feature", "owner", "milestone",
              "scope", "description", "acceptance", "result")
    nodes = []
    for n in data["nodes"]:
        state = deps[n["id"]]
        node = {field: n[field] for field in fields if field in n}
        node.update(rank=state.rank, waiting=state.blocked, pending=len(state.pending))
        nodes.append(node)
    edges = [{k: edge[k] for k in ("from", "to", "type")} for edge in data["edges"]]
    payload = {"title": title, "nodes": nodes, "edges": edges, "auto": auto}
    template = Path(__file__).resolve().parents[1] / "assets" / "viewer" / "graph.html"
    source = template.read_text(encoding="utf-8")
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    output.parent.mkdir(parents=True, exist_ok=True)
    mode = "auto" if auto else "snapshot"
    page = source.replace("__TASK_GRAPH__", encoded, 1).replace(
        "<title>Task graph</title>", f'<title data-tasks="{mode}">{escape(title)}</title>', 1)
    temp = NamedTemporaryFile("w", dir=output.parent, delete=False, encoding="utf-8")
    target = Path(temp.name)
    try:
        with temp:
            temp.write(page)
        target.replace(output)
    finally:
        target.unlink(missing_ok=True)
