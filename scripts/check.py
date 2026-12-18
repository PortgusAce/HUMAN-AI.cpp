# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema", "pyyaml", "ruamel.yaml", "markdown-it-py"]
# ///
"""Check tasks, the project index and document references without changing any files."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

from _store import read_tasks
from markdown_it import MarkdownIt
from project import entries, load_index, locate, missing, read_features, spec_files


def references(root, paths, args, errors):
    from changes import read_changes

    taskfile = locate(root, paths, "tasks.json", args.tasks)
    nodes = read_tasks(taskfile)["nodes"] if taskfile else []
    changes = locate(root, paths, "changes", args.changes)
    ids = {c["id"] for c in read_changes(changes)} if changes else set()
    specs = spec_files(root, paths, args.spec)
    docs = set(root.glob("*.md")) | set(specs)
    for directory in {root / "docs", *(root / k for k in paths if Path(k).name.lower() == "docs")}:
        docs.update(directory.rglob("*.md"))
    docs.update(root / k for k in paths if k.lower().endswith(".md") and (root / k).is_file())

    features = read_features(root, specs)
    criteria = set()
    for key, feature in features.items():
        for field, label in (("title", "title"), ("description", "description"), ("acceptance", "acceptance criteria")):
            if not feature[field]:
                print(f"Note: {key} in {feature['source']} has no {label} yet.")
        for ac, text in feature["acceptance"].items():
            criteria.add(f"{key}/{ac}")
            if not text:
                print(f"Note: {key}/{ac} has no criterion text.")

    md = MarkdownIt().enable("table")
    for file in sorted(docs):
        body = file.read_text(encoding="utf-8-sig")
        for token in md.parse(body):
            for part in token.children or ():
                target = part.attrGet("href") or part.attrGet("src")
                if not target:
                    continue
                name = unquote(re.split(r"[?#]", target, maxsplit=1)[0])
                if not name or re.match(r"^(?:[a-zA-Z][\w+.-]*:|/)", name):
                    continue
                if not (file.parent / name).exists():
                    errors.append(f"{file}: missing link target {name}")

    if nodes and not features:
        print("Note: No recognized feature headings in the Spec. Skipping F and AC reference checks.")
    for node in nodes:
        key = node["id"]
        if features and node.get("feature") and node["feature"] not in features:
            errors.append(f"{key} references an unknown feature {node['feature']}")
        if features:
            for ref in re.findall(r"(?<![A-Za-z0-9])F[0-9]+/AC[0-9]+(?![A-Za-z0-9])", node.get("acceptance", "")):
                if ref not in criteria:
                    errors.append(f"{key} references an unknown acceptance criterion {ref}")
        for change in node.get("pending_changes", []):
            if change not in ids:
                errors.append(f"{key} references an unknown change {change}")
    print(f"Checked documents: {len(docs)}, features: {len(features)}, tasks: {len(nodes)}, changes: {len(ids)}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("tasks", "layout", "references", "all"))
    cli.add_argument("path", type=Path, help="Path to tasks.json for tasks mode or the project root for other modes")
    for key in ("spec", "tasks", "changes"):
        cli.add_argument("--" + key, help="Override the default path within the project")
    args = cli.parse_args()
    if args.mode == "tasks":
        read_tasks(args.path)
        print("Task graph passed validation.")
        return
    root = args.path.resolve()
    if not root.is_dir():
        cli.error(f"Project root not found: {root}")
    paths = {}
    errors = []
    if (root / "project.yaml").is_file():
        paths = dict(entries(load_index(root)["./"]))
    if args.mode in ("layout", "all"):
        if not paths:
            print("Note: No project.yaml found. Skipping the layout check.")
        errors.extend(f"Missing or wrong type: {key}" for key in missing(root, paths))
    if args.mode in ("references", "all"):
        references(root, paths, args, errors)
    if errors:
        sys.exit("\n".join(errors))
    print("No errors found.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    main()
