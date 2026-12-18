---
name: ha-cpp
description: Coordinate software development across people and AI sessions. Use for exploring requirements, planning, implementing, handing off, reviewing, or diagnosing work and keeping project files, specs, tasks, and changes in sync.
---

# HUMAN-AI.cpp

## Keep the project current

**In every phase and session, whoever makes a change updates the affected records.** Coordinate through shared files. No cross-session notifications or manual relays are needed. Leave files untouched when asked only to discuss or inspect. Keep proposals separate from accepted decisions.

When picking up work, use the root `project.yaml` to locate relevant files. If absent, check the project docs and directory tree. Compare the files in scope with current agreements. Preserve undocumented edits, assess their impact, and clarify only when needed. Before handing off, pausing, or finishing, check what actually changed.

- Update the index and links when paths or responsibilities change. Recheck affected features when replacing a prototype. Update README or AGENTS when startup instructions or working agreements change.
- Update Spec for changes to behavior, architecture, or technology choices. Update shared API definitions and check callers. Keep responsibilities, dependencies, acceptance criteria, and progress current in Tasks.
- **Spec and Tasks show only the current state.** For material changes to agreed requirements, tasks, or shared conventions, [record the difference](references/workspace/changes.md) in Changes first. Skip incidental styling, wording, and routine progress updates.

## Match the effort to the change

- For a local tweak like a button color or corner radius, make the change, check the result, and report briefly. Skip a separate ticket, full test run, and formal review. If the tweak belongs to an existing task, verify it as part of that task.
- Plan and review larger changes, handoffs, shared agreements, and work that needs separate tracking. Judge the impact even if only one line changes.
- Solve the whole problem with as little new code as possible. Reuse existing code, standard libraries, and dependencies. Add abstractions and configuration as needed. Preserve essential checks, data safeguards, and verification. Handle one-offs directly. Consider scripts for repeated work or operations that could damage shared data. Prefer extending an existing command.

## Current phase

| Phase | What to agree on | Next |
| --- | --- | --- |
| [01 Discuss](references/phases/01-discuss.md) | Core needs, experience, scope, trade-offs, and layout | Plan once the direction is clear |
| [02 Plan](references/phases/02-plan.md) | Deliverables, acceptance, milestones, dependencies, claims, and handoffs | Implement agreed work when authorized |
| [03 Implement](references/phases/03-implement.md) | Authorized scope, results, and changes affecting other work | Review when ready |
| [04 Review](references/phases/04-review.md) | What passed, failed, remains unverified, or needs user judgment | Finish, return to Implement for rework, or Diagnose unclear failures |
| [05 Diagnose](references/phases/05-diagnose.md) | Symptoms, impact, known causes, and evidence | Implement fixes or return to Plan if expectations change |

Read the relevant phase as needed. Any session can participate in any phase. Before editing, confirm task ownership, scope, and responsibility for shared files.

## Project conventions

Follow user instructions and existing project conventions first. Use these paths and templates as defaults.

- Write project content in the user's language. In structured documents (Spec, API contracts, glossary), keep fixed English labels first. Append a translation after ` · ` when helpful. Write categories, feature names, terms, and prose directly in the user's language. Preserve F, AC, T, and C IDs, JSON/YAML keys, and schema-defined values. Localize descriptive values freely.
- For ongoing projects, index actual paths and their purposes under `./` in [project.yaml](assets/templates/project.yaml). Skip empty placeholders. Add only project-specific terms to the [glossary](assets/templates/GLOSSARY.md).
- Write [Spec](assets/templates/spec.md) in structured Markdown with an overview, architecture diagram, user stories, and tech stack. Categories are optional. Keep feature IDs (F) unique across the project and acceptance criteria IDs (AC) unique within each feature. Keep both stable. When splitting by module, leave an overview and links in `docs/spec.md` and each feature's full text in just one file under `docs/spec/`.
- Link to existing API definitions. Add [docs/api.md](assets/templates/api.md) only when integration needs a shared reference.
- Share one [docs/tasks.json](assets/templates/tasks.json) by default. Follow the [Tasks schema](schemas/tasks.schema.json) and use the [Changes schema](schemas/changes.schema.json) for [internal change records](assets/templates/change.yaml).
- Follow the repository's Git branch, worktree, and review conventions. Preserve others' changes and identify the relevant diff when helpful. Commit, push, or merge only as authorized. Phase transitions never trigger these actions.

## Scripts

From this skill's directory, use `uv run scripts/<entry>.py --help` for options and pass actual project paths. Prefer these tools for shared data.

- [tasks.py](scripts/tasks.py) manages the [task graph](references/workspace/tasks.md), claims, handoffs, acceptance, and HTML exports.
- [changes.py](scripts/changes.py) records changes and tracks pending updates. See [change coordination](references/workspace/changes.md).
- [project.py](scripts/project.py) maintains the index and queries Spec. [check.py](scripts/check.py) checks paths, tasks, and references without writing. See [indexing and checks](references/workspace/project.md).
