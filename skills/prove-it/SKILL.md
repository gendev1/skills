---
name: prove-it
description: Independently verify a proposed bug fix or behavior change against the original reproduction, a nearby variation and an unchanged control. Use when checking a diff or PR before acceptance, especially when the suite already passes.
---

# Prove the fix works

Check the user's claim against running code. Leave source, tests, Git state
and external systems unchanged. Keep the verdict limited to the behavior exercised.

## Pin down the claim

1. Read the request or issue and inspect the actual diff. Identify the base and
   candidate revisions or supplied directories. **A missing base makes a fix
   Inconclusive**, even if every candidate check passes. Still test the candidate
   and report what works. A demonstrated candidate violation always means Failed.
   Check for local edits. Never reset, stash or switch the user's checkout.
   Use separate snapshots when needed.
2. Before looking at the patch's assertions, write down the exact input, the
   externally visible failure, the required result and one behavior to preserve.
   Trace the public call to the decision that changed. Resolve product ambiguity
   with one concrete question. Look up technical facts yourself.

## Try to disprove it

Before creating a probe run this in the target project root. Write only inside
the printed directory, even for one-off scripts. Use absolute paths to the
snapshots. If files are unnecessary, give the complete inline command.

```sh
mkdir -p .scratchpad/wallkthrough/tmp &&
mktemp -d "$PWD/.scratchpad/wallkthrough/tmp/verify.XXXXXXXX"
```

- Run the same small reproduction on base and candidate through the interface
  where the user saw the problem. Keep inputs and environment identical.
  Assert all relevant effects, including ordering, writes and error identity.
  A correct total can hide a wrong allocation. Inspect which row was selected.
- Check that the base fails for the predicted reason. For a new API, confirm
  its absence on the base and exercise its behavior on the candidate. Missing
  dependencies, harness errors and timeouts prove nothing about the change.
- Target the assumption the patch relies on. Cross a fixed bound, repeat a
  supposedly unique value or change order while keeping the required result
  predictable. Also run a control on both versions where the original behavior
  must remain intact.
  Separate findings outside the agreed contract from failures of the fix.
- Run relevant existing tests. When the patch adds a regression, replay just
  that test against the original implementation where practical. Reproduce any
  surprising failure again and isolate the smallest input that still fails.
- Use local, reversible probes. Avoid live services. A lower-level test proves
  only that layer. Run every control even if an earlier assertion fails.

## Report evidence in five short lines at most

Use the first matching verdict. Put it on line one.

1. **Failed** if the candidate violates the agreed behavior.
2. **Inconclusive** if the base is absent, the expected failure was never observed,
   or the candidate, variation or control could not be exercised.
3. **Verified** only when all those checks support the fix.

Give base → candidate observations, strongest variation, control and a runnable
command including the probe path. Name any untested boundary.
