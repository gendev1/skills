---
name: empirical-research
description: "Answer \"should we do this?\" by running something. Checks a new ask or idea against the project's principles and goals, tests the riskiest assumption, and gives a real verdict. Use for /empirical-research, feature requests, \"should we use X\", or a claim nobody has measured."
disable-model-invocation: true
---

# Empirical research

Settle whether an idea is worth doing by observing something, then say what you really think. No is an acceptable answer. Agreement is not the default.

You own the answer, not the code. Anything you build here is throwaway. Leave source, tests, and Git state as you found them.

## 1. Frame

- Say in your own words what the person needs, apart from the solution they named.
- Read `docs/principles.md`, `docs/goals.md`, and `docs/research/log.tsv` if they exist. Carry on without the ones that don't.
- If a principle rules the idea out, you're done testing it. Look for a version that meets the need and keeps the principle.
- If the log already answers this, the answer stands unless a fact behind it changed. Say which.

## 2. Attack the premise

Every ask assumes something, often that the problem exists. Write that assumption as one sentence. Find an observation that would come out differently if it were false, and make that observation first. Many ideas end here, cheaply.

## 3. Set the bar

Before you run the deciding check, log a row with result `open` that says what you'd see if the idea is good, what you'd see if it isn't, and how much noise to expect. A bar set after the number always agrees with you.

```sh
mkdir -p docs/research && log=docs/research/log.tsv
[ -f "$log" ] || printf 'ts\task\tdecision\twhy\tevidence\tresult\n' > "$log"
row() { printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$@" >> "$log"; }
row "cache search" "yes if a repeat search drops below 20 ms, no otherwise" "G1 is 50 ms, runs vary by 2 ms" "bench/search.py" "open"
```

## 4. Run the cheapest thing that could prove it wrong

Go in this order and stop as soon as one settles it.

1. Read the source or the official docs.
2. Measure what exists today.
3. Build the riskiest part as a throwaway in a scratch directory. Smallest script that shows the behavior, no polish. When the design is open, build two or three versions and compare them, including one nobody asked for.

Use realistic sizes and the path a user really takes. Try the probe small first, then give every run a hard limit of one minute. If it hits the limit, cut cases or versions, not the realism. Go longer only when a short run can't give a reliable answer, and say why.

You get one deciding run. Repeat it only if the probe itself was broken. Then answer with what you have. A better version you thought of after seeing the numbers is a new ask with its own bar, so name it as the next step and leave it unbuilt.

## 5. Doubt the result

- Did the work happen, and was it correct? Count errors and look at the output. Fast and empty is not fast.
- Does it repeat? Alternate old and new, at least five runs each. Report the median and range. A gap inside the range is no difference.
- What limits it? If you can't say why the number is what it is, you may have measured something else.
- Does it matter? Give it as a share of what the user waits for or sees.

## 6. Answer

- **Yes.** It cleared the bar.
- **Yes, differently.** Another version meets the need better. Name it.
- **No.** Name the one fact that killed it.
- **Inconclusive.** Not a yes. Name the evidence that is missing.

If what remains is taste or product direction that no experiment can settle, give your recommendation and ask that one question.

Add a row with the verdict. Never edit an old row. A changed answer is a new row. Keep a probe worth rerunning in `docs/research/<ask>/` and point the evidence at it. If the person's need showed a gap in the principles or goals, name it in one line and leave those files alone.

**Reply:** the verdict and the fact that decided it, what you ran with its numbers, which principle or goal it rests on, what you did not check, and what you'd do next.
