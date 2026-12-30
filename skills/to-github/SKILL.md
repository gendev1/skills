---
name: to-github
description: Publish a fully planned local epic to GitHub with the gh CLI. Create one issue per child and a pinned umbrella tracker, resolve sibling references, resume from saved progress, and ask separately before local cleanup. Use when asked to graduate, promote or publish an epic.
---

# Publish the epic to GitHub

You promote one epic's planning markdown to GitHub Issues, then delete the local files. The skill is the bridge between the planning workflow (local markdown) and the implementation workflow (GitHub Issues are the source of truth; implementation sessions read them).

The epic is a coordination container, not an implementation unit. Graduation creates one umbrella tracker issue plus many child issues. The umbrella issue is never implemented directly; each child issue should be small enough to become one readable PR.

Resolve the absolute path to this skill directory as `SKILL_DIR`. Run the commands from the target repository root. All mechanics live in `scripts/graduate.py`. Your job is judgment and confirmation; the script's job is deterministic execution. Do not hand-run `gh issue create` / body-extraction / cross-ref rewriting yourself — a hand-run of this flow once emptied every issue body via a BSD `sed` incompatibility, which is exactly why the script exists.

## When to use

- User asks to graduate / promote / publish an epic ("graduate `file-import` to github").
- User says planning is done for an epic and wants to move on to implementation.
- User explicitly says "push the epic to github" or "create issues from this epic".

Do not use this skill mid-planning. The epic and every issue must already be drafted as local files.

## Inputs

User names the epic. Resolve via `docs/epics/<slug>/`. If the directory or `epic.md` is missing, stop.

If a `.graduated.json` state file exists in the directory, this is a retry — the script reads it and skips already-created issues automatically.

## Conversion model

| Local artifact | GitHub artifact |
| --- | --- |
| `<issue-slug>.md` | One PR-sized GitHub child Issue. Title = issue file's H1. Body = issue file content minus the H1. Labeled `epic:<slug>`. |
| `epic.md` | One **umbrella** tracker Issue. Title = epic title. Body = epic.md content with the Issues section rewritten to a checklist of `#N` child refs. Labeled `epic:<slug>` and `umbrella`. Pinned. Never implemented directly. |
| `research.md` | Not graduated. Internal scratch; gets deleted with the rest. |
| Tasks inside issue files | Stay inline as part of the issue body. They are not separate GitHub Issues. |
| Cross-issue refs (`[x](some-slug.md)`, `` `some-slug` `` in Dependencies, bare `some-slug.md`) | Rewritten to `#N` after all children exist. `## Dependencies` bullets become the exact `- #N — justification` form. `[x](epic.md)` becomes `x (#umbrella)`. |

Labels are auto-created idempotently by the script (`epic:<slug>` green, `umbrella` purple).

## Process

1. **Preflight.**

   ```bash
   python3 "$SKILL_DIR/scripts/graduate.py" preflight <slug>
   ```

   Checks: epic structure, GitHub remote, gh auth, listed-vs-on-disk issue files; prints the creation plan (repo, umbrella title, ordered children, anything already created from a prior partial run). On failure it prints the specific fix — relay it and stop.

   Judgment calls the script leaves to you:
   - It **warns** (doesn't stop) on uncommitted *tracked* changes in the epic dir — ask the user whether they're mid-edit before proceeding. An untracked epic dir is the normal case (epics are never committed) and is not a warning.
   - It **warns** on issue files present on disk but not listed in epic.md — those will be silently skipped; confirm that's intended or fix the epic's Issues section first.

2. **Confirm creation.** Show the plan and ask: "Create N child issues + 1 pinned umbrella in <repo>? [y/N]". This is the single creation-side confirmation; cleanup gets its own later. GitHub creation can't be cleanly undone — never skip this.

3. **Create.**

   ```bash
   python3 "$SKILL_DIR/scripts/graduate.py" create <slug>
   ```

   Runs all three passes: children (state persisted per success), umbrella (checklist rewritten, pinned), cross-ref rewrite (from local sources, deterministic). It also reads back every created body and self-heals if GitHub shows it empty.

   Surface any `WARNING:` lines to the user — especially "dependency `<slug>` is not a sibling": the dependency could not be linked to a child issue.

4. **Confirm cleanup.** Print the script's summary (umbrella URL, child range), then ask: "Local files at docs/epics/<slug>/ are now redundant with GitHub. Delete? [y/N]".

5. **Cleanup** (only on yes):

   ```bash
   python3 "$SKILL_DIR/scripts/graduate.py" cleanup <slug>
   ```

   Verifies the state file and that the umbrella is reachable on GitHub before deleting; refuses otherwise. If the user declines, leave everything (including `.graduated.json` — it prevents double-creation on retry) and tell them cleanup can be re-run later.

6. **Report.** Umbrella URL first, then child numbers, labels, cleanup outcome. Do **not** auto-commit the deletion — remind the user to commit (`git add -A docs/epics && git commit -m 'graduate <slug> to github'`); they control when it lands.

7. **After-graduation follow-ups** (yours, not the script's): if a decisions doc exists at `docs/architecture/decisions/<slug>.md`, fill its umbrella link placeholder (`TODO(to-github)` or the existing marker) and fix any links pointing at the now-deleted epic dir. If the epic declared cross-epic ordering (e.g. "must land before #N of another epic"), offer to add `- #N — reason` blocker bullets to that issue's `## Dependencies` section via `gh issue edit`.

## Failure handling

The state file makes every phase idempotent — the fix for any partial failure is simply re-running `create`:

- **Partial pass-1 failure** (rate limit / network mid-children): re-run; already-created issues are skipped.
- **Umbrella creation failed:** re-run; children are skipped, umbrella + cross-refs retried.
- **Cross-ref rewrite failed:** re-run; rewrite is recomputed from local files and re-applied.
- **User wants to abort after partial creation:** `gh issue close <N> --reason "not planned"` per created issue, then `rm docs/epics/<slug>/.graduated.json`. Closing issues is GitHub's job, not this skill's.

## Cleanup-only mode

If the user invokes `to-github <slug> --cleanup-only`: skip straight to steps 4–5. The script refuses if `.graduated.json` is missing or the umbrella isn't reachable — there'd be no record that the planning content ever made it to GitHub.

## Style

- Confirm-prompt copy is plain and direct: "Delete? [y/N]" — not "Are you sure you'd like to proceed with deletion?".
- All gh operations run against the current repo's remote — never accept a `--repo` override.
- Don't graduate more than one epic per invocation. Single epic, single mental model.
- In issue bodies, prefer bare `#N` over hardcoded `https://github.com/...` URLs — auto-links can't point at the wrong repo.
