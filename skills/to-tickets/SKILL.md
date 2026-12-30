---
name: to-tickets
description: Expand an agreed epic into small GitHub-ready issues, preserving decisions approved in walk-me-through when present. Include a diagram and a self-contained text contract. Draft locally without publishing.
---

# Turn the epic into tickets

One issue, one observable behavior, one reviewable pull request. The implementer
gets the GitHub body and codebase only. The parent, diagrams and chat are optional.

## Verify the handoff before writing anything

Set the working directory to the target project. Read `docs/epics/<slug>/epic.md`.
A supplied walkthrough or the epic's **Walkthrough decisions** line means
the plan is linked. Also check for a match with the helper if the project
has `.scratchpad/wallkthrough/tmp/session.*/decisions.json` files. Only an
unlinked epic with no matching session can use standalone planning.

Locate walk-me-through (normally `../walk-me-through`
relative to this skill). From the target project root run:

```sh
python3 <walk-me-through>/scripts/handoff.py read <slug>
```

On "Select one session", ask which and STOP, even if plans look identical.
Use `--session <directory>` only with an exact path supplied by the user or
previous skill. Never discover, guess or retry a path yourself. Use only the
helper's returned data. Stop on failed read, missing state or stale approval.
Never approve, edit scratch state, or silently switch to standalone planning.
Never read raw session JSON or neighboring projects. For a linked epic run
the same read with `--verify epic` before expansion. A mismatch stops drafting.

Compare the epic and code with the returned example, scope, confirmed choices,
ordered slugs and blockers. Verify **all** chunks before creating any files.
On a conflict, new ambiguity or required split, leave drafts untouched and
resume walk-me-through in the same session. Show the conflicting example
and affected IDs, ask one question and wait for revised approval. Refresh a
stale epic through to-epic before expanding it.

## Check the split

Read `docs/epics/<slug>/epic.md`, relevant discussions and the affected code and
tests. Respect `docs/architecture/decisions/<slug>.md` when present. Trace each
behavior from input to result. Verify the entry points and commands yourself.
Follow calls until you find the function that actually makes the decision.
Open its definition. In the file list cite the exact existing symbol beside
its path, or mark a new symbol and name its existing caller or adjacent test.
Reject a guessed owner, a wrapper that delegates the work or a test-only oracle.

Use the exact filenames linked by top-level bullets under `## Issues`. Write each
beside `epic.md`. Only repair older headings for standalone epics. Ask before
overwriting. Never make a separate issue out of a dependency sub-bullet.

**Hard cap of three production files per issue**, including additions, config,
schema and migrations. Prefer one or two. Associated tests are extra. Name the
files explicitly. No globs, hidden fourth file, or unrelated cleanup.

For standalone epics needing four or more files in one issue, stop before writing. Return a numbered
split with the outcome, exact files and blockers for each new issue. Cover every
original file and ask only whether to use this split. Never offer to waive the cap.

If a material decision is missing or conflicts
with the code, show one example and ask the most blocking question before drafting.

## One body for both readers

Start with an H1 naming the action and outcome, then the body below. Budget 100
visible words and 150 inside the disclosure. Cut repetition before cutting facts.
The title is stripped during publication. Never rely on it to convey a requirement.

```markdown
Epic: [Parent title](epic.md)

Who needs this, what fails today and what must change.

**Example** — One reproducible input and its exact expected result. Include
all required values or name a verified fixture and the exact changes to it.

One focused diagram showing where this behavior fits in the parent flow.

## Acceptance criteria

- [ ] A caller can observe the expected change.
- [ ] A concrete boundary or failure case has a specified result.
- [ ] A named existing behavior stays intact.
- [ ] The patch includes the new regression and the implementation.

<details>
<summary>Implementation contract</summary>

**First step** — Add a failing test in `exact test file` for the example above.
Include that test in the patch. Show the failure before the fix and the pass after.

**Entry and flow** — Name the actual call or event, inputs, transformation and output.
**Rules** — Include exact field names and discriminator values from the code.
State decisions, errors, side effects and exclusions. A reference alone is insufficient.
**Production files (N/3)** — List each repository-relative path, symbol and purpose.
**Tests** — Give the exact command and expected observations. Running the
existing suite alone is insufficient.

</details>

## Dependencies

None.
```

## Check the handoff

- For a linked plan rerun the read before saving. Match each issue to exactly
  one approved chunk, including files, blockers and check. Put each referenced
  decision ID in square brackets and its full rule in the contract, e.g.
  `[basis] Check the original size.` Cover every assigned scope
  item. Omit inactive choices. Never require scratch files to implement an issue.
  After saving run the same read with `--verify issues`. Correct draft omissions
  before reporting success. Never change the approved plan to pass a check.
- Use a clean SVG with the epic's labels and colors. Without a durable image URL,
  embed a fenced `mermaid` flowchart that GitHub renders as SVG. Keep 3–5 nodes,
  dark text on light fills and short labels. Show conditional behavior with
  labeled branches to concrete outcomes. Never rely on local images or upload files.
- Keep code and literal errors in prose. Use simple Mermaid labels like
  `B{"Input valid?"} -->|No| C["Reject without writes"]`. Avoid parentheses
  and embedded quotes in labels. Render locally if available, repair failures
  and flag unverified diagrams.
- Write 2–4 checkboxes including the required new regression. Avoid repeating
  the same rule in the example, criteria and contract. Check the word budget.
  Keep a blank line inside each end of the disclosure and between contract paragraphs.
- If blocked, replace `None.` with one line per real prerequisite using exactly
  ``- `sibling-slug` — required artifact``. The sibling must be linked in the epic.
  State the artifact's contract here so the implementer need not read the sibling.
- Remove the title, diagram and links mentally. Can a new agent identify where
  to start, what to change, what to preserve, and how to prove it? Fix gaps before
  handing off. A diagram must agree with its example and the acceptance checks.
- Compare the complete set with the epic. Every requirement has an owner, every
  blocker is necessary and no dependency cycle exists. Use `to-github` for publication.
