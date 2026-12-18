# /// script
# requires-python = ">=3.10"
# dependencies = ["ruamel.yaml", "markdown-it-py"]
# ///
"""Query the Spec and search, scan or update the project index."""

import argparse
import json
import re
import sys
from io import StringIO
from pathlib import Path

from markdown_it import MarkdownIt
from ruamel.yaml import YAML, YAMLError

yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 10000
IGNORED = {"node_modules", "__pycache__", "venv", "vendor", "dist", "build", "target", "coverage", "out"}


def load_index(root):
    path = root / "project.yaml"
    try:
        doc = yaml.load(path.read_text(encoding="utf-8-sig"))
    except YAMLError as error:
        sys.exit(f"{path}: {error}")
    if not isinstance(doc, dict) or not isinstance(doc.get("./"), dict):
        sys.exit(f"{path} must contain a directory tree rooted at ./")
    return doc


def entries(tree, prefix=""):
    """Yield relative paths and their purposes from the indexed tree."""
    yield prefix or "./", tree.get(".") or ""
    for name, note in tree.items():
        if name == ".":
            continue
        if not isinstance(name, str) or name.rstrip("/") in {"", ".", ".."} or "/" in name[:-1] or "\\" in name or ":" in name:
            sys.exit(f"Each index key must be a single file or directory name. Check {prefix}{name}.")
        key = prefix + name
        if isinstance(note, dict):
            if not name.endswith("/"):
                sys.exit(f"Directory key {key} must end with a slash.")
            yield from entries(note, key)
        else:
            yield key, note or ""


def locate(root, paths, name, explicit=None):
    if explicit:
        path = root / explicit
        if not path.exists():
            sys.exit(f"Path does not exist: {path}")
        return path
    hits = [root / k for k in paths if Path(k).name.lower() == name]
    if len(hits) > 1:
        sys.exit(f"Found multiple matches for {name}. Specify one with --{name.split('.')[0]}.")
    return next((p for p in hits + [root / "docs" / name, root / name] if p.exists()), None)


def spec_files(root, paths, explicit):
    entry = locate(root, paths, "spec.md", explicit) or locate(root, paths, "spec")
    if not entry:
        return []
    folder = entry.with_suffix("") if entry.is_file() else entry
    return ([entry] if entry.is_file() else []) + sorted(folder.rglob("*.md"))


def read_features(root, files):
    """Parse features for queries and reference checks, preserving the original Markdown body."""
    features = {}
    md = MarkdownIt()
    for path in files:
        text = path.read_text(encoding="utf-8-sig")
        source = (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()
        lines = text.splitlines()
        tokens = md.parse(text)
        category = feature = None
        start = 0
        for i, token in enumerate(tokens):
            if token.type == "heading_open" and token.level == 0:
                depth = int(token.tag[1])
                heading = tokens[i + 1].content
                if feature and depth <= 4:
                    feature["description"] = "\n".join(lines[start:token.map[0]]).strip()
                    feature = None
                if depth <= 3:
                    category = None
                found = depth in (3, 4) and re.fullmatch(r"(F[0-9]+)(?:\s+(.+))?", heading)
                if not found:
                    if depth == 3:
                        category = heading
                    elif feature and heading.partition("·")[0].strip().casefold() == "acceptance criteria":
                        lines[token.map[0]] = ""
                    continue
                key, title = found.groups()
                if key in features:
                    sys.exit(f"Duplicate feature {key} in {features[key]['source']} and {source}:{token.map[0]+1}")
                feature = features[key] = dict(id=key, title=title or "", category=category,
                                               source=source, acceptance={})
                start = token.map[1]
            elif feature and token.type == "html_block" and token.content.strip().startswith("<!--"):
                a, b = token.map
                lines[a:b] = [""] * (b - a)
            elif feature and token.type == "list_item_open" and token.level == 1:
                a, b = token.map
                match = re.match(r"^\s*[-*+]\s+(?:\*\*)?(AC[0-9]+)(?:\*\*)?(?:\s+|$)", lines[a])
                if match:
                    ac = match[1]
                    if ac in feature["acceptance"]:
                        sys.exit(f"{source}:{a+1} duplicate criterion ID {feature['id']}/{ac}")
                    feature["acceptance"][ac] = "\n".join([lines[a][match.end():], *lines[a+1:b]]).strip()
                    lines[a:b] = [""] * (b - a)
        if feature:
            feature["description"] = "\n".join(lines[start:]).strip()
    return features


def missing(root, paths):
    for name in paths:
        path = root / name
        if not (path.is_dir() if name.endswith("/") else path.is_file()):
            yield name


def scan(root, paths):
    for name in missing(root, paths):
        print("Missing or wrong type:", name)
    # Scan one level below indexed directories, skipping dependencies and build output.
    for name in paths:
        parent = root / name
        if not name.endswith("/") or not parent.is_dir() or parent.is_symlink():
            continue
        if any(p.startswith(".") or p.lower() in IGNORED for p in Path(name).parts):
            continue
        for child in sorted(parent.iterdir()):
            if child.name.startswith(".") or child.name.lower() in IGNORED or child.is_symlink():
                continue
            if child.is_dir():
                key = child.relative_to(root).as_posix() + "/"
                if key not in paths:
                    print("Unlisted directory:", key)


def update(root, doc, name, purpose, remove):
    rel = Path(name)
    if rel.anchor or ".." in rel.parts or not name.strip():
        sys.exit("Provide a path relative to the project root.")
    if not remove and (not purpose or not purpose.strip()):
        sys.exit("Describe the purpose or use --remove to drop the entry.")
    if remove and purpose is not None:
        sys.exit("Omit the purpose when using --remove.")
    tree = doc["./"]
    for part in rel.parts[:-1]:
        key = part + "/"
        if remove and key not in tree:
            sys.exit(f"Path is not indexed: {rel}")
        note = tree.get(key)
        if not isinstance(note, dict):
            tree[key] = {".": note} if note else {}
        tree = tree[key]
    if remove:
        key = rel.name if rel.name in tree else rel.name + "/"
        if key not in tree or not rel.parts:
            sys.exit(f"Path is not indexed: {rel}")
        del tree[key]
    else:
        path = root / rel
        if not path.exists():
            sys.exit(f"Path does not exist: {path}")
        if not rel.parts:
            tree["."] = purpose
        else:
            key = rel.name + ("/" if path.is_dir() else "")
            if isinstance(tree.get(key), dict):
                tree[key]["."] = purpose
            else:
                tree[key] = purpose

    buf = StringIO()
    yaml.dump(doc, buf)
    (root / "project.yaml").write_text(buf.getvalue(), encoding="utf-8")
    print("Removed index entry:" if remove else "Updated index entry:", rel.as_posix())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    for action in ("locate", "scan", "update", "spec"):
        cmd = sub.add_parser(action)
        cmd.add_argument("root", type=Path)
        if action == "spec":
            cmd.add_argument("--spec", help="Path to the Spec file or directory")
            cmd.add_argument("--feature", help="Show a feature and its acceptance criteria")
            cmd.add_argument("--category", help="Filter by category")
        elif action == "locate":
            cmd.add_argument("term", nargs="?", default="", help="Search term for the path or purpose")
        elif action == "update":
            cmd.add_argument("path", help="Path relative to the project root")
            cmd.add_argument("purpose", nargs="?")
            cmd.add_argument("--remove", action="store_true", help="Remove only the index entry and its children. Keep files on disk.")
    args = cli.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        cli.error(f"Project root not found: {root}")
    if args.action == "spec":
        paths = dict(entries(load_index(root)["./"])) if (root / "project.yaml").is_file() else {}
        files = spec_files(root, paths, args.spec)
        if not files:
            cli.error("Spec not found. Use --spec to specify a file or directory.")
        items = [f for f in read_features(root, files).values() if not args.category or f["category"] == args.category]
        if args.feature:
            result = next((f for f in items if f["id"] == args.feature), None)
            if not result:
                cli.error(f"Feature not found: {args.feature}")
        else:
            result = [{k: f[k] for k in ("id", "title", "category", "source")} for f in items]
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if not (root / "project.yaml").is_file():
        cli.error("No project.yaml found in the project root.")
    doc = load_index(root)
    paths = dict(entries(doc["./"]))
    if args.action == "update":
        update(root, doc, args.path, args.purpose, args.remove)
    elif args.action == "scan":
        scan(root, paths)
    else:
        term = args.term.replace("\\", "/").removeprefix("./").casefold()
        for key, note in paths.items():
            if term in f"{key} {note}".casefold():
                print(key, note, sep="\t")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    main()
