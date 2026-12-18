# HUMAN-AI.cpp

**A lightweight human–AI collaboration protocol for programmers.**

*I deleted all my agent skills. Then I wrote this one.*

## Installation

With [Node.js](https://nodejs.org/) installed, run this from your project root to install HUMAN-AI.cpp for that project.

```sh
npx skills add PortgusAce/HUMAN-AI.cpp
```

To use it across all your Codex projects, choose the global install instead.

```sh
npx skills add PortgusAce/HUMAN-AI.cpp -g -a codex
```

In Codex, mention `$ha-cpp` to use the skill explicitly. The bundled Python tools use [uv](https://docs.astral.sh/uv/) when needed.

## Why one skill?

AI can already do a lot of what we try to teach it through skills. So I started wondering, what if we spent more of that effort on how we work together?

AI already knows what a development process looks like. It also tends to follow whatever I just asked for. Give me a few messages and I can derail a perfectly good plan all by myself.

I put a few ground rules into one skill. There are no new commands to learn or prompts to memorize. I try to say as little as possible about how to write the code. What I care about is figuring out what I actually want at the start of a vibe coding session, then keeping track of who's doing what and how far we've got.

I used to see this line in a lot of `AGENTS.md` files.

> You are a professional {role} with expertise in {field}.

These days, I spend more time trying to get AI to understand what I mean. Sometimes I think the file we really need is `HUMAN.md`.

> The user is a {role}, is interested in {field}, and is familiar with {…}.

That's a metaphor. You don't need to create the file. If AI knows what you're into, what you've built and what you already know, it's much easier to have a conversation that makes sense to you.

## Two things I wanted this skill to handle

1. **Keeping the work on track.** Ever get tired of juggling product requirements, design docs and technical specs? I want to chat as usual and, when I'm ready to build, have both of us know what comes next.
2. **Keeping the project up to date.** AI can write documentation faster than I can read it. But if I write nothing down, a month later I can't remember why we made a decision. It helps to agree on what's worth keeping, where it goes and how to find out what changed.

In both cases I want AI to talk to me in terms I understand. You and I probably have different ideas about when AI should ask us and when it can make the call.

I built this for solo developers. Some parts may not fit a team. Then again, you could always tell AI how your team works and see what it comes up with.

## What's in the skill?

- A flexible [workflow](SKILL.md) with five phases — Discuss, Plan, Implement, Review and Diagnose.
- A way to organize project files and keep the spec, tasks, APIs, project vocabulary, ideas, discussions and change history up to date.
- A task graph that multiple chats can share to track responsibilities, dependencies and progress.

## A few ideas I borrowed for vibe coding

### Grill

A good question changes everything. Most of my projects start with a handful of scattered ideas. Matt Pocock's [Grill](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) helped me sort them out and decide where to draw the line. I added a stopping point for those times when AI suggests a feature I never asked for and then has a dozen questions about it.

### Graph

[Graphify](https://github.com/Graphify-Labs/graphify) and [Archify](https://github.com/tt-a1i/archify) gave me the idea of making relationships easy for people to see and for AI to follow. That's why Tasks is a graph. Collapse it by feature to see overall progress, or expand a feature to see individual tasks and dependencies.

Just ask AI to show you the graph. You can open it offline or keep a snapshot. Check the contents before sharing it. Even collapsed tasks are still in the file.

### Ponytail

Sometimes I ask AI to process a file and end up with the processed file *and* three new scripts for processing files.

What I took from [Ponytail](https://github.com/DietrichGebert/ponytail) is simple. Solve the whole problem with as little new stuff as possible. If it's a one-off, do it and move on. If it keeps coming up, consider keeping a tool for it. The same goes for code, dependencies and docs. There's less to maintain and less to feed back into the next chat.

## A few suggestions

1. I really recommend building a personal knowledge graph. *Who are you? What are you interested in? What have you done before? How do you like to work?* It helps AI figure out what you know and what might need explaining.
2. Keep `AGENTS.md` short. Point to resources you use often and add a few personal preferences and general conventions.
3. Put rules that only apply in specific situations in separate documents and link to them when needed.
4. If you can sketch a UI or describe the backend with a low-code tool or pseudocode, bring that into the conversation. “When I hang up, the screen should look like this prototype. This diagram shows when the audio should stop.”
5. For ideas that span projects, add a line to your global `AGENTS.md` like “Keep my cross-project ideas in `<your folder>`.” Ideas for the current project go in `docs/ideas.md` by default.

Everyone works a little differently. If you like vibe coding with a bit of structure, *this skill might be helpful.*

## Do I have to explain everything again in a new chat?

Say I ask for dark mode in Settings and want the app to remember my choice. We talk it over and agree that the app follows the system theme until I pick one. My choice goes with my account.

- **[Spec](assets/templates/spec.md)** describes what should happen. If I switch to an account without a saved preference, the app should follow the system theme. That's one acceptance criterion.
- **Tasks** records who takes care of what. One chat can handle the whole thing. Or one can work on saving the preference while another builds the settings page and connects the two.
- Later I decide I want a “Use system theme” option. We update Spec and Tasks in place and keep a record of what changed and why in [Changes](assets/templates/change.yaml) when it's worth remembering.

The chats share the same project files. Whoever changes an agreement updates the relevant files so the next chat can pick up where we left off. There's no background sync. Separate copies won't update each other.

And if I just want rounder corners on a button? Change them, take a look and move on.

## Can I change the templates?

Of course. The [templates](assets/templates) are defaults for projects that don't already have their own conventions. Tell AI where you like to keep things and have it record the layout in [project.yaml](assets/templates/project.yaml). Skip any folders you don't need.

Write the [spec](assets/templates/spec.md) in whatever way works for your project. Keep the feature and acceptance IDs so tasks can refer to them. When editing the templates, keep [Tasks](schemas/tasks.schema.json) and [Changes](schemas/changes.schema.json) consistent with their schemas.

## Can I write project docs in my own language?

Yes. Use your language for feature names, categories, glossary entries, descriptions, and acceptance criteria. Keep fixed headings and labels in English, with an optional translation after a middle dot, as in `Acceptance Criteria · Critères d’acceptation`. The parser reads only the English part of that heading. There's no need to translate the rest of the document twice.

Keep IDs like `F001`, `AC1`, `T001`, and `C001` stable. In JSON and YAML, keep field names and fixed values like `in_progress` unchanged. Write descriptive values in your language.
