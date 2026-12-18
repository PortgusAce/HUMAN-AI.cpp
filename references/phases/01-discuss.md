# 01 Discuss

Start with whatever the user brings, from screenshots and references to half-formed ideas. Leave room to explore, question, and revisit them. Skip phase announcements, formal interviews, premature proposals, and routine next steps. A feature in a reference is only a possibility until the user adopts it.

## From exploration to a project

When the user wants to move ahead, establish whether they want to test an idea, build a feature, or start a project. Use this table privately to spot gaps. Carry forward what is clear and discuss only what the current goal needs.

| Topic | What could change the direction |
| --- | --- |
| Motivation and product | Why build it? What will the user get? |
| Use and experience | Who uses it, when, and which actions and outcomes matter most? |
| Scope and future needs | Where does this delivery stop? Which known future needs affect today's choices? |
| Research, UI, and interaction | Which experiences should carry over? What can we reuse? Could a prototype settle a disagreement? |
| Architecture and data | How do modules connect? Who owns the data, where does it live, and how does it flow? |
| Runtime, delivery, and layout | How will it run and deploy? Where are the repository boundaries, code, docs, and assets? |

For new projects, agree on directories, module responsibilities, and repository boundaries during discussion. Record key paths and purposes in [project.yaml](../../assets/templates/project.yaml). Keep the layout of existing projects.

Store reference material in `reference/` and project prototypes, diagrams, or flow data in `prototypes/`, or link to the originals. Beside the relevant feature (F), note which behaviors or constraints apply. Link to specific pages or nodes when useful.

Check existing usage before asking about project jargon. If ambiguity affects a decision, use a concrete scenario to clarify it. Group synonyms and distinguish module-specific meanings.

## Grill only where the answer could change a decision

**If we dropped the AI's suggested feature, would this question still matter to the user's original goal?** If it wouldn't, leave it there. Save promising ideas for later. Explore them when the user asks, and confirm inclusion in scope separately.

- Cover one topic per round, usually with 1–3 independently answerable questions. Show the consequences of each choice in a real scenario, recommend an option, and explain why. Adapt to the answers.
- Verify facts you can check yourself. Explain disagreements over core assumptions. Revisit settled decisions only with new evidence. The user may skip a question, defer it, delegate the choice, or ask for a prototype. Handle routine details and flag assumptions that could change direction.
- After about 3–5 rounds, ask yourself **which unresolved decision would change the next step?** Stop sooner if none remain. Continue if a key disagreement remains or the user wants to go deeper. Respect “leave it there” or “you decide” and stop asking.

## What to keep

Update the [Spec](../../assets/templates/spec.md) incrementally as agreement emerges. Distinguish decisions, assumptions, and open questions. Prefer recording easily misunderstood exclusions, key technical trade-offs, and their reasons in the relevant section of the Spec. When revisiting a feature, explain the impact on the current Spec and Tasks. Keep alternatives separate from agreed requirements.

Keep discussion notes in `docs/` when requested or useful later. Use the project's existing place for ideas, defaulting to `docs/ideas.md`. Create it with the first idea.

- Maintain notes by topic. Date edits and make corrections in place. Strike through only the superseded part and place the new conclusion and any useful rationale beside it. Mark obsolete text explicitly where strikethrough is unavailable. Retain alternatives still under consideration.
- Update the original document first. Split a topic out when it warrants separate maintenance. Keep a current summary at the top of long documents. Use chronological order only when the sequence matters.
- This editing convention applies to discussion notes. Spec and Tasks show the current state. Trace material revisions through [Changes](../workspace/changes.md).

## Confirm the direction

Use a draft or a few sentences to align on the experience, scope, decisions, and assumptions. Skip anything already confirmed. Move to Plan once the direction is clear. If the user authorized only discussion or a feasibility check, stop there.
