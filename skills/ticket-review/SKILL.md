---
name: ticket-review
description: Review a proposed epic or set of GitHub issues before implementation. Use to find missing requirements, oversized tickets, false blockers and acceptance tests that could pass while the feature is broken. Read-only.
---

# Ticket review

Answer one question for the owner. Which ticket can a fresh agent safely pick up now?
Read the agreed design, the actual issue bodies and the target code. Respect the
project glossary and decisions. Never edit drafts, publish, or begin implementation.

## Check what the reader gets

1. For each child, first hide its title, diagrams, parent and conversation. From
   the body and repository alone, identify the caller, concrete input, expected
   result, allowed files and test. Report any missing fact that changes the work.
2. Compare three things for each example: observed today, what the ticket's
   **First step** says happens today, and what the test should assert after the fix.
   Run a safe read-only call where possible. Flag unverified claims. If the first
   two disagree, quote the conflicting instruction and block handoff. For a new
   method, a pre-fix instruction to observe a successful call is impossible.
3. Find the highest existing interface exposing the promised result and a nearby
   test using it. Try a plausible
   broken implementation against the criteria. If it could pass, give the smallest
   distinguishing input and the assertion that would catch it.
4. Now compare with the parent and approved choices. Account for every obligation,
   including negative cases, compatibility, tests and docs. Check the pictures
   against the text. Flag a conflicting rule with its decision ID and example.
   For linked local drafts also run the installed walk-me-through helper from
   the project root: `python3 <walk-me-through>/scripts/handoff.py read <slug> --verify issues`.
   Resolve an ambiguous session with the user. GitHub-only reviews need no scratch files.

## Check what can ship

- Each child must demonstrate one observable outcome with only its prerequisites
  landed. Count config, schemas, migrations and additions toward three production
  files, plus related tests. For a larger change, propose smaller working behaviors.
  For a broad migration keep both forms working, move callers in batches, then retire
  the old form. Preserve all scope in the proposal.
- For every blocker, find the exact artifact promised by the producer and
  required by the consumer. If only the consumer names it, flag a handoff gap.
  Remove the blocker mentally. Shared files can require editing in sequence
  without a business dependency.
  Check missing edges, cycles and completed prerequisites. If status is unavailable,
  distinguish structurally independent tickets from confirmed ready work.

## Reply in five short lines at most

Lead with the highest-impact defect and the ticket it affects, or the ready tickets.
Give the input, expected outcome and smallest correction. State which other tickets
can start. If a policy decision is genuinely missing, ask only that question.
Never invent work to fill a report. If more findings remain, give their count.
