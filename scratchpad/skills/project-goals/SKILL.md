---
name: project-goals
description: "How this project measures success, overall and for each subsystem. Write goals as checks a command can pass or fail, or judge a change against them. Use for /project-goals, \"is this better\", \"what does done mean\", or before optimizing anything."
disable-model-invocation: true
---

# Project goals

Define better so an agent can check it at 3 a.m. without the human. Goals live in `docs/goals.md`, or wherever this project already keeps them.

No file yet, or asked to add to it → **Write**. A change to assess → **Judge**.

## Write

1. Say in your own words who uses this, what they come for, and what would make them leave. Two or three sentences at the top of the file. A misreading costs one message to correct here and a week later on.
2. Trace how a user reaches that result through the real code. Pick one goal for the whole project, then one for each subsystem that can fail while the others look fine. Describe what the user gets, not the work. Three goals that get checked beat ten that don't.
3. Turn each goal into a statement that is true or false. "Search feels fast" isn't. "A search over 20,000 books returns in under 50 ms and finds every match" is. A feature list, a duration, or a test count is not a goal.
4. Build the check. Write the smallest script that drives the real thing the way a user does, at a realistic size. Make it print the number, the errors, and how much work it did. Reuse a script the repo already has. Leave new ones uncommitted.
5. Prove the check can fail. Break the feature in a scratch copy and run it again. If the number doesn't get worse, the check is wrong, so fix it before you go on.
6. Record today's value from real runs, at least five for anything that varies. Give the median, the range, and what limits it. A goal nothing can check yet says `not measured` and names the missing check. Never write a number you didn't get from a run.
7. Name what must stay true while someone chases the number, with its own command. Ask how an agent could hit the target and leave the user worse off. That is what it has to catch.
8. Use the human's target. Without one, propose a target from today's value and what a user would notice, and mark it `proposed`.

Write the file without waiting for approval and leave it uncommitted. Add one line to `AGENTS.md` or `CLAUDE.md` that says when to read it.

```markdown
## Search: find a book before losing the thought

True when a search over 20,000 books returns in under 50 ms and finds every match.

- Check: `python3 bench/search.py 20000`
- Today: 14.6 ms median of 7, range 13.1 to 15.1, bound by parsing the file. 2026-12-31, a1b2c3d.
- Target: under 50 ms (proposed)
- Must stay true: `python3 bench/recall.py` finds 100%
```

**Reply:** your restatement of the goal first, then each goal with today's value and whether it passes, what you broke to prove each check, and the one target you most need the human to confirm.

## Judge

1. Name the goal the change should move before you measure. "None" is a fine answer.
2. Run the check and what must stay true on the old and new versions, alternating, on the same machine and inputs.
3. A gap smaller than the range is no difference. Something that must stay true and no longer is means not done, whatever the number says.
4. Never edit a check in the change it judges, and never relax a target to pass it. If the check is wrong, fix it in its own change and measure both versions again.

**Reply:** better, worse, no difference, or inconclusive. Then old and new numbers with their range, what must stay true, and anything you could not check.
