# Shapes

What goes into each skill and what comes out. The examples are from a made-up invoicing app. Copy the shape, never the content.

## design-principles

**Input:** choices between two options that both worked, reverts, and requests the human turned down. Keep a rule when it happened twice or the human said it as a rule.

**Output:** tradeoffs, defaults, hard invariants. The one that wins a conflict goes first.

```markdown
---
name: design-principles
description: "How this project settles tradeoffs. Read before adding or changing a feature, a dependency, or stored data."
---

# Design principles

Higher wins. If a request breaks an invariant, don't build it. Offer the version that keeps it.

**Invariants**
- A sent invoice never changes. Issue a correction instead.

**Tradeoffs**
- Plain over clever. Take the slower query someone can read at 2 a.m.

**Defaults**
- Dates are the customer's, not the server's.
```

## project-goals

**Input:** what the human put first when two things competed, what they called done or not done, complaints, and the checks the repo already has.

**Output:** priority order and verification bars. A goal is a result someone can check, and every goal names its bar, a command that passes or fails. A line that settles a tradeoff belongs in `design-principles`, so leave it out here. If a bar is missing, build the smallest script that drives the real thing, then break the feature in a scratch copy to prove the script fails. Take today's value from a real run. Mark a target you chose `proposed`.

```markdown
---
name: project-goals
description: "What this project is trying to achieve, in order, and how to check it. Read before choosing what to work on, optimizing, or calling work done."
---

# Project goals

A freelancer gets paid without asking us for help.

In this order. Never lose a higher one to gain a lower one.

1. **Totals are never wrong.** `npm run check:totals` prints 0 mismatches.
2. **Sending feels instant.** `npm run bench:send` stays under 2 s. Today 1.4 s. Proposed.

Done means every check above still passes, and you ran them.
```

## empirical-research

**Input:** ideas that were tried and dropped, claims that turned out wrong, and how the human found out. Also how to run the real thing here, at what size, and how much the numbers vary.

**Output:** primary sources and falsifying prototypes for this project.

```markdown
---
name: empirical-research
description: "How to find out whether an idea is worth building here. Read before acting on a new idea, a speed claim, or \"should we\"."
---

# Empirical research

No is a fine answer.

1. Write the one assumption the idea needs, often that the problem exists.
2. Check it at the source: the code, `docs/tax-rules/`, the provider's own docs. Blog posts are leads.
3. Write down what result would mean no. Then run the smallest throwaway that could show it, on `fixtures/10k-invoices.json`. Timings vary by 5%, so a smaller gap is nothing.
4. One deciding run. A better idea you had after seeing the number is a new question.
5. Answer yes, yes differently, no, or inconclusive, with the fact that decided it. Inconclusive is not yes.
```

## Any other name

`code-review`, `perf-analysis`, or a judgment you keep repeating. **Input:** the decisions of that kind. **Output:** the bar you apply, in the order you apply it.
