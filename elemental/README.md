# Elemental

One skill that makes three. [`elemental-init`](skills/elemental-init/SKILL.md) reads decisions you already made in a project and writes short skills that make the next ones for you. It keeps each skill only if a blind test shows agents decide better with it.

| It makes | From these decisions | The skill holds |
| --- | --- | --- |
| `design-principles` | Choices between two options that both worked, reverts, requests you turned down | Tradeoffs, defaults, hard invariants |
| `project-goals` | What you put first, what you called done, complaints, checks you already have | Priority order, verification bars |
| `empirical-research` | Ideas you tried and dropped, claims that turned out wrong, how you found out | Primary sources, falsifying prototypes |

The decisions come from the project's commits, reverts, closed issues, and review comments, from what you typed to correct an agent there, and from anything you add when you run it. A new project with no history gets up to three questions.

## Use it

Copy it into the project you want to set up.

```sh
mkdir -p .claude/skills && cp -R /path/to/gendev-skills/elemental/skills/elemental-init .claude/skills/
```

Run it once to make all three, or name one to try it by itself. Later, tell it what an agent got wrong and it edits the skill that should have caught it.

```text
/elemental-init
/elemental-init design-principles
/elemental-init it added a network call again. we don't do that
/elemental-init audit
```

The new skills land in `.agents/skills/`, uncommitted, with a link from `.claude/skills/` so Claude Code finds them. Agents read them while they work. You don't have to type their names.

## Where the ideas come from

The split into decide, ship, and evolve, the short judgment files, and the blind test behind every edit are from slides [poteto](https://x.com/poteto) posted in December 2026. The method is from [pstack](https://github.com/cursor/plugins/tree/main/pstack): `correct`, `no-prose`, `automate-me`, and the Eval playbook. These are not poteto's own files.

pstack is MIT licensed, copyright Lauren Tan. The license is in [`LICENSE-pstack`](skills/elemental-init/references/LICENSE-pstack).
