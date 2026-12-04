---
name: feature-plan
description: Use when the user wants an implementation plan for a feature or change written before coding, from an issue, a short description, or a feature-research document, including features spanning several repositories. Asks a capped set of questions and writes one plan file with numbered requirements and acceptance criteria. For investigating unfamiliar code first use feature-research; for stress-testing a decision through an open-ended interview use grilling.
metadata:
  evaluation-status: unmeasured
---

## Scope and integration

Apply this skill to the requested target and task. User instructions and project
conventions take precedence; loading it does not authorize commits, pushes,
publishing, or unrelated changes.

A plan is the artifact a human reviews before any code is written. Make it
clear enough for a human to approve and precise enough for an agent to
implement without guessing.

## 1. Gather inputs

Read, in order:

- the request: an issue, a ticket, or the user's description;
- the matching research document, found by slug or topic in the project's
  research location (default `docs/research/`). If its recorded commits are
  behind `HEAD` on the paths it cites, re-check those findings before relying
  on them;
- the project rules: `AGENTS.md`, architecture or convention docs, and the
  test setup of each repository in scope.

When the feature touches code nobody has researched and the user has not
already decided the approach, run `feature-research` first.

Done when you can name every repository and module the plan changes.

## 2. Ask the questions

Ask only decisions you cannot settle from the inputs, at most seven in total,
in rounds of up to three. Rank them by how much the answer changes the plan.
Give your recommended answer with each, worded so "yes" accepts it.

Stop asking once three things are settled: the happy path, the failure cases,
and the boundaries (which repository and module owns each part). Every
remaining decision becomes a stated assumption in the plan, where the reviewer
can override it.

## 3. Write the plan

Write the plan with this skeleton:

```markdown
---
research: <path to the research document, if any>
date: <YYYY-MM-DD>
---

# <Title>

## Goal
## Non-goals
## Requirements
### REQ-01: <short name>
<what must be true>
- [ ] <acceptance criterion: an observable, checkable result>
- [ ] <acceptance criterion>
## Changes
<per repository, in dependency order: shared contracts and producers before
consumers; each change names the files or modules and the REQ IDs it serves>
## Test Strategy
## Assumptions
## Risks and Open Points
```

Every requirement carries at least two acceptance criteria. Check the plan
against the project rules from step 1 (domain boundaries, endpoint and naming
conventions, test strategy) and fix any conflict before you finish.

Follow the project's existing location for plans when it has one. Otherwise
write `docs/plans/<slug>.plan.md` in the same `docs/` folder as the research
document, reusing its slug so the two link by name; without research, use the
root of the folder the session started in.

## 4. Report

Give the user the plan's path, the requirement list, and the assumptions they
should check. Implementation is a separate, requested step; it follows the
plan's change order with `ponytail` and, where tests can run,
`test-driven-development`. When implementation falls well short of the plan,
treat that as a gap in the plan or the research: fix those documents first,
then implement again.
