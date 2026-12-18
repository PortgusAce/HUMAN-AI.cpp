# Changes across sessions

Spec and Tasks show the current state. Changes keeps an internal history. Task graph exports omit that history.

## What to record

- Write the initial requirements and plan directly in Spec and Tasks. After that, append a [change entry](../../assets/templates/change.yaml) for material additions, removals, splits, or merges of agreed requirements or tasks. Include changes to scope, dependencies, roles, shared interfaces, or acceptance criteria. A change to either requirements or tasks alone qualifies.
- Skip local color and corner radius adjustments, copy edits, fixes that restore agreed behavior, routine claims, and progress updates. If a color now indicates a different business state, record the change in meaning. Leave unadopted ideas in discussion notes or the project's idea list.

## How to record a change

Find the directory in `project.yaml`. By default, each topic has a `docs/changes/<topic>.yaml` file containing a top-level list of entries that follow the [Changes schema](../../schemas/changes.schema.json). Keep all topic files in one directory and share a single sequence of C IDs. One decision gets one entry even if it affects several modules. A later revision gets a new entry.

- `record` fills in `id` and today's `date`. For a past decision, supply the date it was confirmed (YYYY-MM-DD). Summarize the change in `title`. Set `owner` to the person or role responsible for coordinating the update. `reason` is optional.
- Include at least one item in `changes`. Give its `scope`, `target`, `before`, and `after`. Quote only what changed. Use `None` for the previous value of an addition and `Canceled` for the new value of a cancellation. Preserve the mapping between old and new IDs when splitting or merging.

Run from the skill directory, substituting actual project paths. Pass one JSON object to `--data` or use `@path` for a YAML or JSON file outside the history directory. Supply `--tasks` and `--mark` together only if existing tasks need the change.

```shell
uv run scripts/changes.py record docs/changes/theme.yaml --data '{"title":"Restore the default theme","owner":"frontend","changes":[{"scope":"requirement","target":"F001","before":"Choose light or dark only","after":"Allow users to follow the system theme again"}]}'
uv run scripts/changes.py record docs/changes/call.yaml --data '@entry.yaml' --tasks docs/tasks.json --mark T001 T002
uv run scripts/changes.py list docs/changes --target F001
```

`list` validates all topic files, checks for duplicate IDs, and outputs JSON. Use `--id`, `--owner`, and `--target` for exact matches.

## How to sync

1. The initiating session records the differences before updating current documents. Add the same C ID to `pending_changes` on every task that needs an update or recheck, including delivered tickets and affected interface consumers. Recording history alone requires no new task.
2. Update the Spec, interfaces, Tasks, and related references in place. Keep task scope, dependencies, and acceptance criteria current. Capture any relevant prior conclusions in the change entry before replacing or clearing invalid results.
3. Each session checks its tasks and prerequisites before claiming, resuming, or delivering work. Look up pending change entries as needed. Recheck past results against the new criteria before claiming they pass. Pause only work affected by inconsistent records. The claiming session handles work in progress. The change owner follows up on the rest.

Confirm the new scope ticket by ticket. Recheck delivered work or return it to the backlog. Clear each marker once addressed. Track progress in the task graph and leave historical entries intact.

## Shared task graph

`sync` updates only the shared graph. With just the task file, it lists pending changes. When marking tasks manually, use a recorded change ID. Other sessions can flag work in progress. The claiming session clears those flags. If the environment lacks a session ID, use `--session-id` with the same ID used to claim the task.

```shell
uv run scripts/changes.py sync docs/tasks.json --mark C007 T1 T2
uv run scripts/changes.py sync docs/tasks.json
uv run scripts/changes.py sync docs/tasks.json --resolve C007 T2
```

Resolve `Direct` entries individually. `Inherited` entries clear when resolved on the originating tasks. Mark downstream tasks directly if they also need changes or rechecks.

For delivered tasks, add `--verified` after a successful recheck and `--result "Updated verification evidence"` if the evidence changed. Prerequisites must be satisfied. This resolves the change only. An `implemented` ticket still needs `finish --accept` once all criteria pass. Use `--reopen` to return a ticket to the backlog and clear its previous result.
