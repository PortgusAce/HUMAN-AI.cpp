# Tasks, roles, and acceptance

## What deserves a ticket?

- **F · Feature** describes something the user can do. It belongs in the Spec, as in `F001 Choose a theme and remember it`.
- **T · Task** describes a result worth tracking that can be delivered and verified independently. A ticket should make clear who takes it, what they deliver, and how to tell when it's done. Split work where parts can ship independently, depend on one another, or pass to different sessions.

“Improve settings” leaves the deliverable unclear. For separate backend and frontend roles, use “Save and retrieve theme preferences” and “Switch themes in settings and restore the choice on refresh.” One ticket is enough if one session can deliver the feature in one go. Keep steps like adding a field, wiring up an event, or adjusting a corner radius inside that ticket.

Use `feature` to link a task to the Spec. One F can have several tasks. Standalone maintenance tasks can omit `feature`. The graph contains only tasks, so nodes need no extra type field. Use uppercase F or T followed by digits, preferably starting with F001 and T001. Keep IDs stable when order or ownership changes.

## Ticket contents

Start with the [empty template](../../assets/templates/tasks.json). Each task requires `id`, `title`, `status`, and `owner`. Use `null` for an unassigned role. Summarize the outcome in the title. Use `description` for relevant context, decisions, or links, `scope` for responsibility boundaries, and `milestone` for grouping. Link to existing information where available.

Keep only current agreements and the latest valid result on each ticket. Before revising requirements or task scope, [record the differences](changes.md). Remove stale references. Keep only unresolved IDs in `pending_changes`.

| Status | Meaning |
| --- | --- |
| `backlog` | The goal is recorded. Details may still be open. |
| `ready` | `acceptance` contains a statement or a reference to the Spec. Flag any judgment reserved for the user. |
| `in_progress` | Claimed. Only the session doing the work belongs in `session_id`. |
| `implemented` | `result` describes what was delivered, verified, and left to confirm. |
| `accepted` | All criteria passed and `result` includes the evidence. A task can go straight from `in_progress` to acceptance when all criteria are objective and verified. |
| `canceled` | Keep the original ID and adjust affected dependencies. |

If a check fails, rework the original ticket. If the user requested a review only, report findings. Fixing one detail does not establish that the full ticket passes. [Sync changes](changes.md) when new requirements affect accepted work.

## Edges between tasks

Connect two distinct tasks in the graph, even across features. All examples use `from: T002` and `to: T001`.

| Edge `type` | Meaning | Blocking? |
| --- | --- | --- |
| `requires` | T002 depends on T001. Start T002 once T001 is implemented or accepted. | Yes. Cycles are invalid. |
| `sequence` | Prefer T002 before T001. | No |
| `relates_to` | T002 and T001 are related. Direction is irrelevant. Add the edge once. | No |

Omit edges between unrelated tasks. Only `requires` propagates pending changes. Store the feature, milestone, and role on the node.

## Query and export

Run [tasks.py](../../scripts/tasks.py) from the skill directory. Replace example paths with the task file all sessions share.

```shell
uv run scripts/tasks.py query docs/tasks.json --owner frontend --available
uv run scripts/tasks.py query docs/tasks.json --task T002
uv run scripts/tasks.py summary docs/tasks.json --by milestone
uv run scripts/tasks.py export docs/tasks.json --title "Project progress"
uv run scripts/tasks.py export docs/tasks.json -o snapshots/M1.html
```

- Combine `--feature`, `--owner`, `--session-id`, `--milestone`, and `--status` with `query` or `summary`. Use `--available` for claimable tickets or `--blocked` for unmet prerequisites or pending changes. A single-ticket query also returns adjacent edges.
- Group summaries by `owner`, `milestone`, or `feature`. Delivered tickets with pending changes or upstream rework temporarily count as `needs_review` and drop out of delivery totals. Use `query` for the original status. The `available` and `blocked` counts overlap the status totals. Keep them separate.
- The first `export` creates an HTML file beside the task file with the same base name. Writes through `tasks.py` or `changes.py` update that page. Refresh to see the latest graph. After manual JSON edits, run `export` again. Delete the HTML file to stop automatic updates. If saving succeeded but the page update failed, just export again.
- Use `-o` with a different path for a static snapshot. Snapshots never update automatically or overwrite existing snapshots. The graph reads only Tasks. Collapse or expand by feature ID without losing cross-group relationships. Filters affect only the view. The exported file includes all task text.

## Plan and adjust

```shell
uv run scripts/tasks.py add docs/tasks.json '[{"title":"Save theme","owner":"backend"},{"title":"Switch themes in settings","owner":"frontend"}]'
uv run scripts/tasks.py update docs/tasks.json '{"id":"T001","status":"ready","acceptance":"The saved theme can be retrieved after signing in again"}'
uv run scripts/tasks.py link docs/tasks.json T002 requires T001
```

The first `add` can create the task file. Automatic IDs continue from the highest T number, including canceled tasks. The default status is `backlog`. If any item in a batch fails validation, nothing is written.

`add` and `update` accept a JSON object or array, `"@plan.json"` for a file, or `-` for standard input. `update` matches by `id` and changes only the supplied fields. Set a field to `null` to remove an optional value or clear the role. Direct status changes are limited to transitions between `backlog` and `ready`. Remove edges with `unlink` using the same arguments as `link`.

## Claim, hand off, and deliver

```shell
uv run scripts/tasks.py claim docs/tasks.json --owner backend
uv run scripts/tasks.py finish docs/tasks.json T001 --result "Retrieved the dark theme after signing in again" --accept
```

- Repeat `--owner` to include several roles, or use `--task T001` to name a ticket. Omitting both limits claims to unassigned tickets. The session ID defaults to `CODEX_THREAD_ID` or `CODEX_SESSION_ID`. If neither is available, give each concurrent session a stable, distinct `--session-id`. Omit the ID only when working in one session, since the script then cannot verify who takes over.
- Hand off with `release docs/tasks.json T001 --handoff "Saved the preference. Verify retrieval next."`. The ticket returns to `ready` with a note for the next session. Delivery clears the note.
- `finish` rechecks prerequisites and pending changes. Omit `--accept` while verification is outstanding. After all checks pass, run `finish` again with `--accept` and the complete conclusion. `--result` replaces the previous result. The responsible session performs the review and the script records its judgment.
- Use `reopen docs/tasks.json T001` for rework or `cancel docs/tasks.json T001` to cancel. Check downstream deliveries and reopen only those whose evidence no longer holds. Unmet `requires` dependencies block work along the chain. Adjust dependencies when canceling a prerequisite. If changes are pending, [sync them](changes.md) first.

The script checks the [schema](../../schemas/tasks.schema.json) and graph relationships before saving. After manual edits, run `uv run scripts/check.py tasks docs/tasks.json`.
