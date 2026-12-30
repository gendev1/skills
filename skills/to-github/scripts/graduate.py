#!/usr/bin/env python3
"""graduate.py — deterministic mechanics for the to-github skill.

Subcommands:
  preflight <slug>   run all checks, print the creation plan; exit 1 with a fix
                     message on any failure. Creates nothing.
  create <slug>      pass 1 (children) + pass 2 (umbrella, pinned) + pass 3
                     (cross-ref rewrite). Idempotent: resumes from
                     docs/epics/<slug>/.graduated.json on retry.
  cleanup <slug>     verify GitHub artifacts exist (state file + one live
                     issue), then delete the local epic directory.

The driving agent owns the two confirmations (plan approval before `create`,
deletion approval before `cleanup`); this script never prompts.

Hard-won details encoded here so they never regress:
  - Issue bodies are extracted in Python (strip H1, strip leading blank
    lines). A BSD/GNU sed incompatibility once emptied every body silently.
  - After each `gh issue create`, the body is read back and self-healed via
    `gh issue edit` if GitHub shows it empty while the local body is not.
  - An untracked epic directory is the NORMAL case (epics are never
    committed); preflight only warns about tracked modifications.
  - Cross-refs are rewritten from the local files (deterministic), not from
    fetched bodies; `## Dependencies` bullets become the exact `- #N — ...`
    format.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NoReturn

EPIC_LABEL_COLOR = "0e8a16"
UMBRELLA_LABEL_COLOR = "5319e7"
SLUG_RE = r"[a-z0-9][a-z0-9-]*"


def sh(args, check=True):
    """Run a command, return stdout. On failure with check=True, exit loudly."""
    res = subprocess.run(args, capture_output=True, text=True)
    if check and res.returncode != 0:
        die(f"command failed: {' '.join(args)}\n{res.stderr.strip()}")
    return res


def die(msg) -> NoReturn:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def warn(msg):
    print(f"WARNING: {msg}", file=sys.stderr)


def epic_dir(slug):
    return Path("docs/epics") / slug


def state_path(slug):
    return epic_dir(slug) / ".graduated.json"


def load_state(slug):
    p = state_path(slug)
    if p.exists():
        return json.loads(p.read_text())
    return {"children": {}, "umbrella": None}


def save_state(slug, state):
    p = state_path(slug)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    tmp.replace(p)


# --------------------------------------------------------------------------
# Epic parsing


def split_title_body(md_text, path):
    lines = md_text.split("\n")
    if not lines or not lines[0].startswith("# "):
        die(f"{path}: first line must be an H1 title")
    title = lines[0][2:].strip()
    body = "\n".join(lines[1:]).lstrip("\n")
    return title, body


def issues_section_span(epic_text):
    """Return (start, end) character offsets of the ## Issues section body
    (after the heading line, up to the next ## heading or EOF)."""
    m = re.search(r"^##+\s*(?:\d+\.\s*)?Issues\s*$", epic_text, re.MULTILINE)
    if not m:
        die("epic.md has no '## Issues' section")
    start = m.end()
    nxt = re.search(r"^## ", epic_text[start:], re.MULTILINE)
    end = start + nxt.start() if nxt else len(epic_text)
    return start, end


def ordered_issue_slugs(epic_text):
    """Issue slugs in the order they are linked inside the Issues section."""
    start, end = issues_section_span(epic_text)
    section = epic_text[start:end]
    slugs = []
    for m in re.finditer(rf"\(({SLUG_RE})\.md\)", section):
        s = m.group(1)
        if s not in ("epic", "research") and s not in slugs:
            slugs.append(s)
    return slugs


# --------------------------------------------------------------------------
# Cross-ref rewriting


def rewrite_refs(text, slug_to_num, umbrella_num=None):
    """Rewrite sibling-file references to #N GitHub refs.

    - [text](epic.md)        -> text (#U)        (only if umbrella_num known)
    - [text](some-slug.md)   -> #N
    - bare some-slug.md      -> #N
    - `some-slug`            -> #N   (sibling slugs only)
    """
    out = text
    if umbrella_num is not None:
        out = re.sub(r"\[([^\]]*)\]\(epic\.md\)", rf"\1 (#{umbrella_num})", out)
    for slug, num in slug_to_num.items():
        out = re.sub(rf"\[[^\]]*\]\({re.escape(slug)}\.md\)", f"#{num}", out)
        out = re.sub(rf"(?<![\w/]){re.escape(slug)}\.md", f"#{num}", out)
        out = out.replace(f"`{slug}`", f"#{num}")
    return out


def warn_unknown_dependencies(body, slug_to_num, child_slug):
    """Dependencies bullets naming a slug that is not a sibling are planning
    errors the user should see (the slug can't be rewritten to #N)."""
    m = re.search(r"^## Dependencies\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    if not m:
        return
    for dep in re.finditer(rf"^- `({SLUG_RE})`", m.group(1), re.MULTILINE):
        if dep.group(1) not in slug_to_num:
            warn(
                f"{child_slug}: dependency `{dep.group(1)}` is not a sibling "
                f"issue in this epic — left unrewritten, fix before implementation"
            )


def umbrella_body(epic_text, slug_to_num):
    """Epic body (H1 stripped) with the Issues section rewritten to a
    checklist of #N refs. Top-level bullets gain `- [ ] #N — `; sub-bullets
    and prose keep their shape with sibling refs resolved."""
    _, body = split_title_body(epic_text, "epic.md")
    start, end = issues_section_span(body)
    section = body[start:end]

    out_lines = []
    for line in section.split("\n"):
        m = re.match(r"^- (.*)$", line)
        sm = re.search(rf"\(({SLUG_RE})\.md\)", line)
        if m and sm and sm.group(1) in slug_to_num:
            num = slug_to_num[sm.group(1)]
            # the bullet's own link keeps its text (the issue title); the
            # checklist ref at the front is the canonical #N
            rest = re.sub(rf"\[([^\]]*)\]\({re.escape(sm.group(1))}\.md\)",
                          r"\1", m.group(1), count=1)
            rest = rewrite_refs(rest, slug_to_num)
            out_lines.append(f"- [ ] #{num} — {rest.strip()}")
        else:
            out_lines.append(rewrite_refs(line, slug_to_num))
    return body[:start] + "\n".join(out_lines) + body[end:]


# --------------------------------------------------------------------------
# gh helpers


def gh_create_issue(title, body, labels):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(body)
        tmp = f.name
    try:
        res = sh(["gh", "issue", "create", "--title", title,
                  "--body-file", tmp, "--label", ",".join(labels)])
    finally:
        Path(tmp).unlink(missing_ok=True)
    url = res.stdout.strip().split("\n")[-1]
    num = int(url.rstrip("/").rsplit("/", 1)[1])
    return num, url


def gh_issue_body(num):
    return sh(["gh", "issue", "view", str(num), "--json", "body",
               "--jq", ".body"]).stdout


def gh_edit_body(num, body):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(body)
        tmp = f.name
    try:
        sh(["gh", "issue", "edit", str(num), "--body-file", tmp])
    finally:
        Path(tmp).unlink(missing_ok=True)


def verify_or_heal_body(num, expected_body, context):
    """GitHub showing an empty body for a non-empty local body has happened
    (tooling bug). Read back and repair rather than trusting the create."""
    if expected_body.strip() and not gh_issue_body(num).strip():
        warn(f"{context}: #{num} body empty on GitHub — repairing via gh issue edit")
        gh_edit_body(num, expected_body)


# --------------------------------------------------------------------------
# Subcommands


def cmd_preflight(slug):
    d = epic_dir(slug)
    epic_md = d / "epic.md"
    if not epic_md.exists():
        die(f"{epic_md} not found — nothing to graduate")

    # 1. Tracked modifications only; untracked is the normal pre-graduation state.
    res = sh(["git", "status", "--short", str(d)])
    tracked_mods = [l for l in res.stdout.splitlines() if l and not l.startswith("??")]
    if tracked_mods:
        warn(f"uncommitted tracked changes in {d} — confirm the user is not mid-edit:\n"
             + "\n".join(tracked_mods))

    # 2. GitHub remote.
    res = sh(["git", "remote", "get-url", "origin"], check=False)
    if res.returncode != 0 or "github.com" not in res.stdout:
        die("no github.com origin remote — run `gh repo create` or add a remote")
    repo = res.stdout.strip()

    # 3. gh auth.
    if sh(["gh", "auth", "status"], check=False).returncode != 0:
        die("gh CLI not authenticated — run `gh auth login`")

    # 4 + 5. Structure and listing consistency.
    epic_text = epic_md.read_text()
    listed = ordered_issue_slugs(epic_text)
    if not listed:
        die("epic.md Issues section links no <slug>.md issue files")
    on_disk = {p.stem for p in d.glob("*.md")} - {"epic", "research"}
    missing = [s for s in listed if not (d / f"{s}.md").exists()]
    if missing:
        die(f"issue file(s) listed in epic.md but missing on disk: {', '.join(missing)}")
    unlisted = sorted(on_disk - set(listed))
    if unlisted:
        warn(f"issue file(s) on disk but not listed in epic.md (will NOT graduate): "
             f"{', '.join(unlisted)}")

    title, _ = split_title_body(epic_text, epic_md)
    state = load_state(slug)
    done = [s for s in listed if s in state["children"]]
    print(f"repo:     {repo}")
    print(f"umbrella: {title}")
    print(f"labels:   epic:{slug}, umbrella")
    print(f"children ({len(listed)}):")
    for i, s in enumerate(listed, 1):
        t, _ = split_title_body((d / f"{s}.md").read_text(), s)
        mark = f" [already created: #{state['children'][s]['number']}]" if s in done else ""
        print(f"  [{i}] {s} — {t}{mark}")
    if state["umbrella"]:
        print(f"umbrella already created: #{state['umbrella']['number']}")
    print("preflight OK")


def cmd_create(slug):
    d = epic_dir(slug)
    epic_text = (d / "epic.md").read_text()
    epic_title, _ = split_title_body(epic_text, "epic.md")
    listed = ordered_issue_slugs(epic_text)
    state = load_state(slug)

    epic_label = f"epic:{slug}"
    sh(["gh", "label", "create", epic_label, "--color", EPIC_LABEL_COLOR], check=False)
    sh(["gh", "label", "create", "umbrella", "--color", UMBRELLA_LABEL_COLOR], check=False)

    # Pass 1 — children.
    for islug in listed:
        if islug in state["children"]:
            print(f"skip (exists): #{state['children'][islug]['number']} {islug}")
            continue
        title, body = split_title_body((d / f"{islug}.md").read_text(), islug)
        num, url = gh_create_issue(title, body, [epic_label])
        verify_or_heal_body(num, body, islug)
        state["children"][islug] = {"number": num, "url": url}
        save_state(slug, state)
        print(f"created #{num} {islug}")

    slug_to_num = {s: v["number"] for s, v in state["children"].items()}

    # Pass 2 — umbrella.
    if state["umbrella"]:
        print(f"skip (exists): umbrella #{state['umbrella']['number']}")
    else:
        body = umbrella_body(epic_text, slug_to_num)
        num, url = gh_create_issue(epic_title, body, [epic_label, "umbrella"])
        verify_or_heal_body(num, body, "umbrella")
        sh(["gh", "issue", "pin", str(num)], check=False)
        state["umbrella"] = {"number": num, "url": url}
        save_state(slug, state)
        print(f"created umbrella #{num} (pinned)")

    # Pass 3 — cross-ref rewrite, from local sources (deterministic).
    umbrella_num = state["umbrella"]["number"]
    rewritten = 0
    for islug in listed:
        _, body = split_title_body((d / f"{islug}.md").read_text(), islug)
        warn_unknown_dependencies(body, slug_to_num, islug)
        new = rewrite_refs(body, slug_to_num, umbrella_num)
        if new != body:
            gh_edit_body(slug_to_num[islug], new)
            rewritten += 1
            print(f"cross-refs resolved in #{slug_to_num[islug]} {islug}")
    print(f"\n✓ umbrella: {state['umbrella']['url']}")
    print(f"✓ {len(listed)} children, {rewritten} bodies cross-ref-rewritten")
    print(f"✓ labels: {epic_label}, umbrella")
    print(f"\nLocal files at {d}/ are now redundant with GitHub.")
    print(f"Next: confirm deletion with the user, then run: graduate.py cleanup {slug}")


def cmd_cleanup(slug):
    d = epic_dir(slug)
    state = load_state(slug)
    if not state["umbrella"] or not state["children"]:
        die(f"{state_path(slug)} missing or incomplete — refusing to delete "
            "planning content with no record of GitHub creation")
    num = state["umbrella"]["number"]
    if sh(["gh", "issue", "view", str(num)], check=False).returncode != 0:
        die(f"umbrella #{num} not reachable on GitHub — refusing to delete local files")
    sh(["rm", "-rf", str(d)])
    print(f"Deleted {d}/")
    print("Remember to commit the deletion: "
          f"git add -A docs/epics && git commit -m 'graduate {slug} to github'")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["preflight", "create", "cleanup"])
    ap.add_argument("slug")
    args = ap.parse_args()
    if not Path("docs/epics").is_dir():
        die("run from the repository root (docs/epics/ not found)")
    {"preflight": cmd_preflight, "create": cmd_create, "cleanup": cmd_cleanup}[args.command](args.slug)


if __name__ == "__main__":
    main()
