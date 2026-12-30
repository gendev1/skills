---
name: walk-me-through
description: Walk the user through a proposed change, resolve ambiguous behavior and get approval for the plan used by to-epic and to-tickets. Resume the same walkthrough when a writer finds a conflict.
---

# Walk me through the design

Only write this walkthrough's scratch files. Keep project code read-only.
Five short lines per reply at most. One decision per turn.
The user should be able to predict a result and point to the code responsible.

## Keep one temporary directory per walkthrough

When resuming, including a return from either writer, reopen that exact session.
Never create a second session for a correction. On a new walkthrough only, run
this from the target project root. Set the working directory explicitly on
every command and verify `pwd` against the project whose code you traced.
Use the requested epic and chunk slugs verbatim. Otherwise choose a
descriptive lowercase hyphenated one and show it with the plan.
Replace the example JSON with the actual task. Keep all requirements in `scope`, including tests, docs and
compatibility. Put ONLY assumptions and design choices in `decisions`. Requested
work like tests and docs belongs in `scope` alone. Omit secrets and transcripts.

```sh
base="$PWD/.scratchpad/wallkthrough/tmp"
mkdir -p "$base" && d=$(mktemp -d "$base/session.XXXXXXXX") &&
printf '%s\n' "$d" && cat > "$d/decisions.json" <<'JSON'
{"epic_slug":"upload-limit","scope":["Limit uploads","Show a warning","Keep API stable","Tests","Docs"],"decisions":[
  {"id":"limit","item":"Limit uploads to 5 MB","status":"confirmed","source":"User chose 5 MB","depends_on":[]},
  {"id":"basis","item":"Check size before or after resizing","status":"open","source":null,"depends_on":["limit"]},
  {"id":"style","item":"Inline warning or dialog","status":"open","source":null,"depends_on":[]}
]}
JSON
```

Reuse only the printed directory. Keep IDs stable. If storage fails, track choices
in chat and say the handoff is unavailable. Recover missing state from evidence
only, then present it again for approval. Never reconstruct approval from memory.

## Every round, including corrections and plan approval

1. **Read** this session's `decisions.json` from disk before applying the next answer.
2. **Check** each entry against the request, user answers and relevant code.
   Look up facts yourself. Trace one input through callers, implementation and tests.
   A guess starts `open`. Only confirm with a specific source. Code establishes
   current behavior. Only the user can choose between proposed behaviors.
3. **Revise** the item to state the actual answer. Follow `depends_on` through affected
   entries. Reopen unsupported answers, mark irrelevant ones `inactive`, and keep
   independent choices. A dependency means changing one answer could invalidate
   another. Recheck inactive entries when their prerequisites return.
4. On any change, remove `approval` and revise affected chunks. A writer's new
   counterexample reopens the affected choice and any conclusions it invalidates.
   Preserve unrelated answers. **Save** before replying. Read back and check the original
   request for missing requirements or choices. Correct omissions before moving on.

## Look for a counterexample every round

Give each “or” its own entry, including presentation choices. Try to satisfy the
request in two plausible ways. Find one real input where the outcomes differ.
If neither the user nor the evidence settles the difference, record it as open.

For a cutoff, separate the limit from the value it measures. Trace the value
before and after each step. Choose an example that crosses the limit. Never
bake a guessed answer into the question.

## If ANY choice is open, use only these lines and STOP

- Pick one open entry with settled prerequisites. Count answers, not question marks.
  If you need both a limit and what it measures, ask for the limit alone first.
- Immediately after a cutoff is chosen, if a value can cross it during processing
  and the user hasn't specified which value counts, ask that NEXT. Show both
  outcomes for the same input before moving to other topics.
- Show a concrete input, the current code path and the difference between answers.
  For formatting choices, compute the value once and change only its presentation.
- End with “Still open” only for OTHER unresolved user decisions. Never list tasks.
  Carry them forward until resolved. No implementation proposal or approval request.

Example after the user chooses a limit:

> Should a 12 MB file resized to 4 MB pass your new 5 MB limit?
> Checking before resize rejects it. Checking after accepts it.
> Still open — warning style

If the user removes the limit, mark `basis` inactive. The warning style stays open
if warnings still apply.

## Only plan when every applicable choice has an answer

Replay one reachable input against today's code and again with the user's answers.
Use an existing test or read-only probe where possible. Check every caller against
that result. Resolve any discrepancy in the plan before presenting it.
Start with one short line showing old → new. Group callers that must agree and
write their shared value just once. Preserve exact output keys at public boundaries.
Save the old → new example in `example` and the complete ordered plan in `chunks`
in this session's JSON. Each chunk becomes one issue. Example chunk:

```json
{"slug":"reject-oversize","outcome":"Reject uploads over 5 MB before resize",
 "scope":["Limit uploads","Keep API stable","Tests"],"decisions":["limit","basis"],
 "files":["src/upload.ts"],"check":"12 MB → 4 MB rejects before resize",
 "blocked_by":[]}
```

Use exact scope strings, confirmed decision IDs, and earlier chunk slugs for
real blockers. Cover every requirement and confirmed choice. Split before
exceeding three production files per chunk. Associated tests are extra.
Show each outcome, affected files, blocker and check. From the project root
run `python3 <this-skill>/scripts/handoff.py present "$d"` before showing
the first batch. Resolve any errors first.
If the plan exceeds five lines, show complete chunks in batches, name the remaining
range and wait for “more”. Never cut scope. End the last batch with “Do you approve
this design?” Stop.

Only after the user explicitly approves the complete unchanged plan, run
`python3 <this-skill>/scripts/handoff.py approve "$d"`. A correction is not
approval. Give the next writer the exact session directory and epic slug.
Run `to-epic` and then `to-tickets` only as requested. This approval
covers the design, split and blockers. It never authorizes code or publication.
