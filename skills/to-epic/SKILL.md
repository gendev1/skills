---
name: to-epic
description: Turn a plan approved in walk-me-through or an agreed standalone feature into a visual epic with small testable issues. Draft locally for GitHub. Use to-tickets to expand approved slices.
---

# Turn the design into an epic

A reader should be able to predict what changes for a customer, follow one example
through the system and decide whether to approve the work.

## Read the approved design first

Set the working directory to the target project. If a walkthrough was requested
or `.scratchpad/wallkthrough/tmp/session.*/decisions.json` exists, use the helper
in the installed walk-me-through skill (normally `../walk-me-through`).
Use the feature's epic slug, never the project directory name as a default.
Run this **before** reading individual sessions or creating directories:

```sh
python3 <walk-me-through>/scripts/handoff.py read <slug>
```

On "Select one session", ask which and STOP, even if plans look identical.
Use `--session <directory>` only with an exact path supplied by the user or
the active walkthrough. Never discover, guess or retry a path yourself.
"No matching walkthrough" permits standalone planning only when no walkthrough
was requested or active. All other errors stop drafting. Only walk-me-through
can change, present or approve state. Use only the helper's returned data and
the target project's code. Never read raw session JSON, neighboring workspaces
or previous drafts for policy. Omit discarded choices, even as exclusions.

Use the returned example, scope, confirmed decisions and ordered chunks as
the design. One chunk becomes one link with exactly its slug and blockers.
Trace the example against the code, including today's result. Do not replan
or ask again for unchanged chunks. If evidence invalidates
a choice, new ambiguity arises or scope needs to change, write no drafts.
Resume walk-me-through in that exact session with the conflicting example
and affected IDs. Ask one question and wait for revised approval.

## Standalone planning

1. Read the request, linked discussions, project instructions and applicable decisions.
   Trace the real entry point, data flow and tests. Separate shipped behavior from
   proposals. Identify the highest existing interface that can demonstrate success.
2. Try two interpretations on one input. If the outcomes differ and the evidence
   cannot settle the choice, show the consequences and ask one question. Wait.
   Never invent business policy, costs or measurements.
3. Map each requested behavior and constraint to a child. Each child delivers one
   observable change through the necessary layers, with its own passing tests.
   Count likely edits now. **At most three production files per child**, plus
   directly related tests. Count new files, config, schemas and migrations.
   Split by behavior before exceeding the cap. For broad migrations, introduce
   compatibility, migrate callers in small batches, then retire the old form.
4. Order blockers first. A dependency means the child cannot work without a
   specific result from its sibling. Independent slices can start together.
   Check for cycles, omissions and accidental scope expansion.

## Write the GitHub body

Create `docs/epics/<slug>/epic.md` in the target project. Ask before overwriting.
Write an H1 that names the actual feature and its user outcome, then the body
below. Replace every instruction with project facts. Keep the
visible prose under 120 words excluding the issue list. No implementation checklist.

```markdown
One sentence on who struggles today and why. One on what they should be able to do.

**Example** — Concrete input → current result → required result.
Include every required field a reader needs to reproduce it.

## Where it fits

One system diagram. Connect the entry point through each changed step to its
consumer. Show every child outcome, including alternate entry points.

## How it works

One internal diagram. Draw a decision diamond with two labeled paths ending
in concrete results. Use the example's actual values. Route a fallback only
through its trigger. Say what must stay true in one sentence.

<details>
<summary>Decisions, limits and verification</summary>

State the agreed rules, exclusions and relevant decision IDs in plain text.
For a linked plan include a line beginning **Walkthrough decisions** with
each returned ID in square brackets and its meaning, e.g. `[basis] Check the original size.`
Never include scratch paths or raw JSON.
Name the public behavior to test and the evidence that would disprove the design.

</details>

## Issues

- **[First outcome](first-outcome.md)** — one observable result
- **[Next outcome](next-outcome.md)** — one observable result
  - Depends on `first-outcome` for the specific prerequisite
```

## Visual and publication checks

- Use a clean SVG for each diagram. For GitHub without durable hosted images,
  use fenced `mermaid` flowcharts that render as SVG directly in the issue.
  Never link a local image that disappears on graduation. Do not upload assets.
- Keep code and literal errors in prose. For Mermaid use simple quoted words
  like `B{"Input valid?"} -->|No| C["Reject without writes"]`. Avoid parentheses
  and embedded quotes in labels. Render each block locally if a renderer is
  available. Repair failures before handoff. Flag any unverified diagrams.
- Use 3–6 nodes, short labels and dark text on light fills. Blue means existing,
  violet means proposed and amber means exceptional. Reuse names in children.
  Keep horizontal paths to three nodes or use top-down layout.
- Give each conditional fallback its own diamond and label both outgoing arrows.
  Stop each path at the selected result. Never connect two alternative results
  in sequence. Trace the example and its opposite through the arrows. Fix disconnected steps,
  misleading paths and new features marked existing. Check the example against
  the real input schema. Never describe a policy as already shipped.
- Read the body without the diagrams. Keep the business rule, example and constraints
  understandable there. Expand technical details only inside the disclosure.
- Under `## Issues`, use one top-level bullet per child with one relative Markdown
  link. Use unique lowercase hyphenated slugs. Reserve `epic.md` and `research.md`.
  Keep dependency notes indented. Each referenced slug must exist in the list.
- For a linked plan, rerun the read before saving. Write one indented
  `Depends on` line per blocker. After saving run the same read command with
  `--verify epic`. Correct draft omissions before reporting success. A failed
  verification blocks expansion. If requested, run `to-tickets` with the same session.
- Stop at the local draft. Ask for approval of the split and blockers before
  expanding unless the user already approved them. Never publish from this skill.
