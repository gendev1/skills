# Elemental skills

Three skills based on how [poteto](https://x.com/poteto) works, kept apart from the rest of this repo so each can be tested by itself.

| Skill | What it does | Writes to |
| --- | --- | --- |
| [design-principles](skills/design-principles/SKILL.md) | Writes the rules your project decides by, decides with them, or proves which ones earn their place | `docs/principles.md` |
| [project-goals](skills/project-goals/SKILL.md) | Turns success into checks a command can pass or fail, or judges a change against them | `docs/goals.md` |
| [empirical-research](skills/empirical-research/SKILL.md) | Answers "should we do this?" by running something, then gives a real verdict | `docs/research/log.tsv` |

Each one works alone. If the other files exist, `empirical-research` reads them.

## Install one at a time

Copy a single skill into the project you want to test it in.

```sh
mkdir -p .claude/skills && cp -R /path/to/gendev-skills/scratchpad/skills/design-principles .claude/skills/
```

They run only when you type their name, like the skills in pstack.

```text
/design-principles write ours down
/design-principles prove never break a link. real calls i made: ...
/project-goals set them up
/project-goals judge this branch
/empirical-research should find handle typos?
```

## Where the ideas come from

[poteto](https://x.com/poteto) described these three in a post in December 2026. No published copy turned up as of 2026-12-31, so these are built from [pstack](https://github.com/cursor/plugins/tree/main/pstack), which is public. They are not poteto's own files.

| Skill | Built from |
| --- | --- |
| design-principles | The 24 principle skills, `correct`, `automate-me`, `no-prose` and the Eval playbook |
| project-goals | The Hillclimb playbook, `figure-it-out`, `benchmark-checklist`, `create-verification-skill` and `in-your-own-words` |
| empirical-research | The Prototype and Investigation playbooks, Attack the Premise, Explain the Number and `show-me-your-work` |

pstack is MIT licensed, copyright Lauren Tan. The license is in [`LICENSE-pstack`](skills/design-principles/references/LICENSE-pstack).
