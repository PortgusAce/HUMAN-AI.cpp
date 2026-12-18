# Project index and consistency checks

Run from the skill directory. Replace `ROOT` with the project root.

## Find and maintain paths

```shell
uv run scripts/project.py locate ROOT audio
uv run scripts/project.py scan ROOT
uv run scripts/project.py update ROOT src/audio "Capture and play call audio"
uv run scripts/project.py update ROOT src/old-audio --remove
```

- `locate` searches [project.yaml](../../assets/templates/project.yaml) by path or purpose. Omit the search term to list the full index.
- `scan` reports missing paths, type mismatches, and subdirectories worth indexing. It looks one level below each indexed directory, skipping hidden directories, common dependencies, and build outputs. Index only what is useful.
- `update` adds or edits an existing path in the index. After moving files, use `--remove` to drop the old entry. Removing a directory from the index also removes its child entries. Files on disk stay intact.

## Query the Spec

```shell
uv run scripts/project.py spec ROOT
uv run scripts/project.py spec ROOT --category "Character interaction"
uv run scripts/project.py spec ROOT --feature F002
```

The command reads [Markdown](../../assets/templates/spec.md) directly. By default it lists feature IDs, titles, categories, and source paths as a JSON array. `--category` filters by category name. `--feature` returns one feature object with the Markdown body in `description` and criteria keyed by AC ID in `acceptance`. No separate index is needed.

- `### Character interaction` is an optional category. `#### F001 Text chat` starts a feature. Keep feature IDs unique across the project. When splitting the Spec into modules, link to the content from the main file without repeating feature headings.
- Keep the fixed English headings in the Spec. A localized label may follow ` · `. Categories, feature titles, and prose can use any language. The parser preserves their full text, including middle dots.
- Inside each feature, use `##### Acceptance Criteria` and `- **AC1** …`. The parser matches the English heading before the first `·`, ignoring case. It leaves other subheadings in the feature description. Keep criterion IDs unique within the feature. Code blocks retain their original text.
- `project.yaml` is optional. The command reads `docs/spec.md` and modules under `docs/spec/` by default. Use `--spec` for a different entry file or directory.

## Read-only checks

```shell
uv run scripts/check.py tasks ROOT/docs/tasks.json
uv run scripts/check.py layout ROOT
uv run scripts/check.py references ROOT
uv run scripts/check.py all ROOT
```

| Scope | Checks |
| --- | --- |
| `tasks` | Schema, nodes, and edges in one task graph |
| `layout` | Whether indexed paths exist and match their file or directory type |
| `references` | Task graph, Changes schema, duplicate F and C IDs, duplicate AC IDs within a feature, task links to features, references such as `F001/AC1` in acceptance criteria, pending C IDs, and relative Markdown links |
| `all` | Both layout and reference checks |

`references` and `all` look up filenames in the index first, then check `docs/` and the project root. Override locations with `--spec notes/product.md --tasks plan/board.json --changes notes/history`. Spec checks cover the entry file and modules in the directory sharing its base name. You can also specify a directory directly. Missing optional files need no placeholders.

Incomplete feature titles, bodies, or criteria produce warnings. With no recognized feature IDs, the checker skips F and AC reference checks. It checks local link targets in Markdown files at the root, under `docs/`, in the Spec, and in the index. It skips page anchors. These checks cannot tell whether the implementation behaves as documented.
