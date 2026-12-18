# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema"]
# ///
"""Query, edit and export the shared task graph or claim a task."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from _store import SESSION_ID, dependencies, edit_tasks, owned, read_tasks


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in {
        "query": "Filter tasks and see what blocks them", "summary": "Summarize progress by status",
        "add": "Add one or more tasks", "update": "Update selected fields on one or more tasks by ID",
        "link": "Add an edge", "unlink": "Remove an edge",
        "claim": "Claim an available task", "release": "Release a task in progress",
        "finish": "Mark a task as implemented or accepted", "reopen": "Return a task to the backlog", "cancel": "Cancel a task and keep its ID",
        "export": "Export an offline HTML task graph",
    }.items():
        p = commands.add_parser(name, help=help_text, description=help_text)
        p.add_argument("path", type=Path, help="Path to the shared tasks.json file")
        if name == "export":
            p.add_argument("-o", "--output", type=Path, help="The default HTML file next to the task graph updates with script edits. Choose another path for a static snapshot.")
            p.add_argument("--title")
            continue
        if name in ("query", "summary", "claim"):
            p.add_argument("--task")
            p.add_argument("--owner", action="append", help="Role name. Repeat to include multiple roles.")
        if name in ("query", "summary"):
            for field in ("feature", "milestone", "status", "session-id"):
                p.add_argument("--" + field)
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--available", action="store_true", help="Show only tasks available to claim")
            mode.add_argument("--blocked", action="store_true", help="Show only tasks with unmet dependencies or pending changes")
            if name == "summary":
                p.add_argument("--by", choices=("feature", "milestone", "owner"))
            continue
        if name != "add":
            p.add_argument("--session-id", default=SESSION_ID)
        if name in ("add", "update"):
            p.add_argument("patch", help="A JSON object or array, @path to a file, or - for standard input")
        elif name != "claim":
            p.add_argument("task")
            if name in ("link", "unlink"):
                p.add_argument("kind", choices=("requires", "sequence", "relates_to"))
                p.add_argument("target")
            elif name == "finish":
                p.add_argument("--result", required=True, help="Replace the previous result with the current outcome and verification evidence")
                p.add_argument("--accept", action="store_true", help="All acceptance criteria have been met")
            elif name == "release":
                p.add_argument("--handoff", help="Current progress, blockers and next steps")
    args = parser.parse_args()
    session = getattr(args, "session_id", None)
    if session is not None and (not session or any(c.isspace() for c in session)):
        parser.error("Session ID cannot be empty or contain whitespace")
    return args


def matching(data, args):
    deps = dependencies(data)
    for node in data["nodes"]:
        key = node["id"]
        if (args.task and key != args.task) or (args.owner and node["owner"] not in args.owner):
            continue
        waiting = bool(deps[key].pending or (deps[key].blocked and node["status"] != "canceled"))
        available = node["status"] == "ready" and not node.get("session_id") and not waiting
        if args.command == "claim":
            if available and (args.owner or args.task or node["owner"] is None):
                yield node
            continue
        if any(getattr(args, f) is not None and node.get(f) != getattr(args, f)
               for f in ("feature", "milestone", "status", "session_id")):
            continue
        if (args.available and not available) or (args.blocked and not waiting):
            continue
        item = dict(node, available=available, blocked=waiting, blocked_by=deps[key].blocked,
                    waiting_changes=sorted(deps[key].pending))
        if args.task:
            item["edges"] = [e for e in data["edges"] if key in (e["from"], e["to"])]
        yield item


def read_patch(text):
    try:
        if text == "-":
            text = sys.stdin.read()
        elif text.startswith("@"):
            text = Path(text[1:]).read_text(encoding="utf-8-sig")
        items = json.loads(text)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    if isinstance(items, dict):
        items = [items]
    if not isinstance(items, list) or not items or not all(isinstance(i, dict) for i in items):
        sys.exit("Provide a task object or a nonempty array of task objects.")
    return items


def patch_nodes(data, items, args):
    nodes = {n["id"]: n for n in data["nodes"]}
    if args.command == "add":
        ids = [*nodes, *(i["id"] for i in items if "id" in i)]
        last = max((int(k[1:]) for k in ids if isinstance(k, str) and k[1:].isdecimal()), default=0)
    changed = []
    for fields in items:
        if {"session_id", "result", "pending_changes", "handoff"} & fields.keys():
            sys.exit("Use the dedicated commands to update claims, results, handoffs and pending changes.")
        if args.command == "add":
            if "id" not in fields:
                last += 1
                fields["id"] = f"T{last:03d}"
            node = {"status": "backlog", "owner": None}
            data["nodes"].append(node)
        else:
            node = owned(nodes, fields.get("id"), args.session_id)
        if "status" in fields and not (node["status"] in ("backlog", "ready")
                                       and fields["status"] in ("backlog", "ready")):
            sys.exit("Only backlog and ready can be set directly. Use the dedicated commands for other statuses.")
        for k, v in fields.items():
            if v is None and k != "owner":
                node.pop(k, None)
            else:
                node[k] = v
        changed.append(fields["id"])
    return changed


def transition(data, args):
    cmd = args.command
    if cmd == "claim":
        node = next(matching(data, args), None)
        if not node:
            sys.exit("No tasks available to claim. Use query to check roles, statuses, dependencies and pending changes.")
        node.update(status="in_progress", session_id=args.session_id)
        if not args.session_id:
            print("Cannot verify the claimant without a session ID. Set --session-id when working across sessions.", file=sys.stderr)
        return node["id"]

    key = args.task
    node = owned({n["id"]: n for n in data["nodes"]}, key, args.session_id)
    state = node["status"]
    if cmd in ("link", "unlink"):
        edge = {"from": key, "type": args.kind, "to": args.target}
        if cmd == "link":
            data["edges"].append(edge)
        else:
            for e in data["edges"]:
                pair = (e["from"], e["to"])
                if e["type"] == args.kind and (pair == (key, args.target)
                        or args.kind == "relates_to" and pair == (args.target, key)):
                    data["edges"].remove(e)
                    break
            else:
                sys.exit("Edge not found.")
        return edge
    if cmd == "finish":
        if state not in ("in_progress", "implemented") or not args.result.strip():
            sys.exit("Only in_progress or implemented tasks can be delivered. Provide a nonempty result.")
        deps = dependencies(data)[key]
        if deps.blocked or deps.pending:
            sys.exit("This task has unmet dependencies or pending changes.")
        state = "accepted" if args.accept else "implemented"
        node["result"] = f"{date.today()} {state} · {args.result.strip()}"
        node.pop("handoff", None)
    elif cmd == "release":
        if state != "in_progress":
            sys.exit("Only tasks in progress can be released.")
        if args.handoff:
            node["handoff"] = args.handoff
        state = "ready"
    else:
        if cmd == "reopen" and state not in ("implemented", "accepted"):
            sys.exit("Only implemented or accepted tasks can be reopened.")
        if dependencies(data)[key].pending:
            sys.exit("Resolve pending changes first.")
        state = "backlog" if cmd == "reopen" else "canceled"
        node.pop("result", None)
        node.pop("handoff", None)
    node.update(status=state, session_id=None)
    return {"id": key, "status": state}


def main():
    args = arguments()
    if args.command == "export":
        from _graph import export_graph
        export_graph(args.path, args.output, args.title)
        return
    if args.command in ("query", "summary"):
        rows = matching(read_tasks(args.path), args)
        if args.command == "query":
            result = list(rows)
        else:
            groups = defaultdict(Counter)
            for item in rows:
                counts = groups[(item.get(args.by) or "Ungrouped") if args.by else "all"]
                counts["total"] += 1
                recheck = item["blocked"] and item["status"] in {"accepted", "implemented"}
                counts["needs_review" if recheck else item["status"]] += 1
                counts["available"] += int(item["available"])
                counts["blocked"] += int(item["blocked"])
            result = groups
    elif args.command in ("add", "update"):
        items = read_patch(args.patch)
        with edit_tasks(args.path, create=args.command == "add") as data:
            result = patch_nodes(data, items, args)
    else:
        with edit_tasks(args.path) as data:
            result = transition(data, args)
    print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    main()
