# [Project name] Spec

<!-- Keep the English section headings. Optionally append " · [translation]".
Write category names, feature titles, stories, and criteria in the user's language. Keep F and AC IDs unchanged. -->

## Overview

[Who uses this, and when? What do they do from start to finish? What outcome do they get?]

<!-- State the current scope, key assumptions, and open questions. Briefly explain any exclusions that readers might mistake for requirements. -->

## Architecture

```text
[User entry point] ↔ [Core module] ↔ [Data or external service]
```

<!-- Show the actual relationships, responsibilities, and system boundaries. -->

## Features

### [Feature category]

#### F001 [Feature name]

As a [user], I want to [action] so that [outcome].

[Describe how the system responds to the user's actions. Include key states, exceptions, and business rules as needed.]

<!-- Link to relevant references or prototypes and specify what to adopt, e.g. “Use the hang-up interaction from the call screen. Colors are still undecided.” -->

##### Acceptance Criteria

- **AC1** [Give a concrete scenario and an observable result that satisfies the requirement.]

<!-- Categories are optional. Feature IDs must be unique across the project and AC IDs within each feature. Keep IDs stable when reordering or regrouping.
If the Spec spans several modules, link to them here. Put each feature heading only in its module document. -->

## Tech Stack

[List technologies and tools by purpose. Note constraints and open choices that affect delivery.]

<!-- For decisions that involve a real trade-off, are hard to reverse, and would be hard to understand later, record the choice, rationale, and alternatives nearby. Architectural decisions can go next to the diagram. -->
