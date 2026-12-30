# Gendev Skills

Six skills for understanding a change, turning it into small GitHub issues and checking the result.

## Install

From the project where you want to use the skills, point the [Skills CLI](https://github.com/vercel-labs/skills) at your local checkout.

```sh
npx skills add /path/to/gendev-skills --skill '*' -a codex claude-code -y
```

Keep only the agents you use. Replace `--skill '*'` with `--skill prove-it` for a single skill. Install the full set to share approved plans between skills.

## Use

Start with a real example, such as “Walk me through what happens when the second row in an import is invalid.”

| Skill | What you get |
| --- | --- |
| [walk-me-through](skills/walk-me-through/SKILL.md) | One decision at a time and a plan you can approve |
| [to-epic](skills/to-epic/SKILL.md) | A local epic with a business example and two diagrams |
| [to-tickets](skills/to-tickets/SKILL.md) | Issues scoped to three production files each, plus tests |
| [ticket-review](skills/ticket-review/SKILL.md) | A check for missing requirements, weak tests and false blockers |
| [to-github](skills/to-github/SKILL.md) | A GitHub tracker and child issues after confirmation |
| [prove-it](skills/prove-it/SKILL.md) | A comparison of the original failure, proposed fix and a control case |

The planning and publishing helpers use Python 3. Publishing also requires an authenticated GitHub CLI. Local drafts live in `docs/epics/`. Keep `.scratchpad/` out of version control in the target project. It contains local walkthrough state and test probes.
