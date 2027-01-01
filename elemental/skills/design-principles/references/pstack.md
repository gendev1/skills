# General principles from pstack

Adapted from the principle skills in [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, MIT License. See `LICENSE-pstack` beside this file. Use these where the project's own file is silent. The project's file wins.

**How much to build**

- **Laziness Protocol.** Prefer deletion and the smallest change that solves the problem.
- **Foundational Thinking.** Choose the core types and data structures before writing logic.
- **Redesign from First Principles.** Integrate a new requirement as if it had been there from day one.
- **Attack the Premise.** When two fixes that share an assumption fail, write the assumption down and test it before the next fix.
- **Subtract Before You Add.** Remove dead weight, then build on the simpler base.
- **Minimize Reader Load.** Cut the layers and hidden state a reader must hold in their head.
- **Outcome-Oriented Execution.** In a planned rewrite, converge on the target design. Don't preserve throwaway compatibility states.
- **Experience First.** Choose the user's result over implementation convenience. Ship less, ship better.
- **Exhaust the Design Space.** With no precedent, build two or three competing prototypes before committing.
- **Build the Lever.** Write the script that does or proves the work, so a reviewer can rerun it.

**Where things live**

- **Model the Domain.** Encode repeated rules in one structure, not scattered conditionals.
- **Boundary Discipline.** Validate where data enters the system and trust it inside.
- **Type System Discipline.** Make illegal states impossible to write.
- **Make Operations Idempotent.** A retry after a crash lands on the same end state.
- **Migrate Callers Then Delete Legacy APIs.** When no outside user depends on the old API, move and delete in one wave.
- **Separate Before Serializing Shared State.** Remove the sharing before you add a lock.

**What counts as proof**

- **Prove It Works.** Check the real artifact. "It compiles" and self-reports don't count.
- **Fix Root Causes.** Reproduce, then fix the first place the system went wrong, not where it surfaced.
- **Sequence Work into Verifiable Units.** End each small step in a check before starting the next.
- **Test Behavior, Not Implementation.** A test fails when the behavior breaks and survives a change to the internals.
- **Explain the Number.** Name what limits a measurement and rule out that it measured something else.

**How to work with the human**

- **Guard the Context Window.** Send bulk reading elsewhere and keep the findings.
- **Never Block on the Human.** Proceed on reversible work and present the result. Product direction comes from the human.
- **Encode Lessons in Structure.** On the second correction, build a check instead of writing more text.
