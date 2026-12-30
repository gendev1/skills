"""Validate, present and approve a walkthrough. Writers may only read."""

import argparse
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(".scratchpad/wallkthrough/tmp").resolve()


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def slug(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value)


def validate(plan):
    require(slug(plan["epic_slug"]) and plan["example"].strip(), "Missing slug or example")
    require(all(isinstance(plan[k], list) for k in ("scope", "decisions", "chunks")),
            "Expected arrays for scope, decisions and chunks")
    scope = set(plan["scope"])
    require(scope and plan["chunks"], "Missing scope or chunks")
    confirmed = set()
    ids = set()
    for choice in plan["decisions"]:
        key = choice["id"]
        require(isinstance(choice["depends_on"], list), f"Invalid prerequisites: {key}")
        require(key and key not in ids, f"Duplicate or empty decision ID: {key}")
        ids.add(key)
        if choice["status"] == "inactive":
            continue
        require(choice["status"] == "confirmed" and choice["source"] and choice["item"].strip(),
                f"Unresolved decision: {key}")
        confirmed.add(key)
    remaining = {d["id"]: set(d["depends_on"]) for d in plan["decisions"] if d["id"] in confirmed}
    while remaining:
        ready = {key for key, deps in remaining.items() if not deps}
        require(ready, f"Cyclic or unconfirmed prerequisites: {list(remaining)}")
        remaining = {key: deps - ready for key, deps in remaining.items() if key not in ready}

    seen, covered, used = set(), set(), set()
    for chunk in plan["chunks"]:
        name = chunk["slug"]
        require(all(isinstance(chunk[k], list) for k in ("scope", "decisions", "blocked_by", "files")),
                f"Expected arrays for scope, decisions, blockers and files: {name}")
        require(slug(name) and name not in seen | {"epic", "research"}, f"Invalid issue slug: {name}")
        require(chunk["outcome"].strip() and chunk["check"].strip(), f"Missing outcome or check: {name}")
        require(len(chunk["files"]) <= 3, f"Expected at most three production files: {name}")
        for path in chunk["files"]:
            require(path.strip() and not Path(path).is_absolute() and ".." not in Path(path).parts
                    and not any(c in path for c in "*?["), f"Expected a project-relative file: {path}")
        require(set(chunk["blocked_by"]) <= seen, f"Unknown or later blocker: {name}")
        require(chunk["scope"] and set(chunk["scope"]) <= scope, f"Invalid scope: {name}")
        require(set(chunk["decisions"]) <= confirmed, f"Unconfirmed choice: {name}")
        seen.add(name)
        covered.update(chunk["scope"])
        used.update(chunk["decisions"])
    require(covered == scope, f"Unassigned scope: {scope - covered}")
    require(used == confirmed, f"Unassigned decisions: {confirmed - used}")


def verify_drafts(plan, stage):
    folder = Path("docs/epics") / plan["epic_slug"]
    epic = (folder / "epic.md").read_text()
    chunks = plan["chunks"]
    section = epic.partition("\n## Issues\n")[2].split("\n## ", 1)[0]
    links = re.findall(r"^- .*?\]\(([a-z0-9-]+)\.md\)", section, re.M)
    require(links == [c["slug"] for c in chunks], "Epic issue order differs from approved chunks")
    require("**Walkthrough decisions**" in epic, "Missing walkthrough decisions")
    disclosed = epic.split("**Walkthrough decisions**", 1)[1].split("</details>", 1)[0]
    inactive = []
    for decision in plan["decisions"]:
        key = decision["id"]
        if decision["status"] == "confirmed":
            require(f"[{key}]" in disclosed, f"Missing approved decision [{key}] in epic")
        else:
            inactive.extend([f"[{key}]", decision["item"]])
    require(not any(text in epic for text in inactive), "Inactive decision in epic")
    bullets = re.split(r"^- ", section, flags=re.M)[1:]
    for chunk, bullet in zip(chunks, bullets):
        name = chunk["slug"]
        blockers = set(chunk["blocked_by"])
        require(set(re.findall(r"Depends on `([a-z0-9-]+)`", bullet)) == blockers,
                f"Epic blockers disagree: {name}")
        if stage == "epic":
            continue
        body = (folder / f"{name}.md").read_text()
        require(not any(text in body for text in inactive), f"Inactive decision in {name}")
        require("](epic.md)" in body and "\n## Dependencies\n" in body,
                f"Missing epic link or Dependencies section: {name}")
        contract = body.partition("<details>")[2].partition("</details>")[0]
        for text in chunk["files"] + [f"[{key}]" for key in chunk["decisions"]]:
            require(text in contract, f"{name} contract missing {text}")
        deps = body.partition("\n## Dependencies\n")[2]
        require(set(re.findall(r"^- `([a-z0-9-]+)`", deps, re.M)) == blockers,
                f"Issue blockers disagree: {name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["present", "approve", "read"])
    parser.add_argument("target", help="session directory, or epic slug for read")
    parser.add_argument("--session", type=Path, help="exact session for read")
    parser.add_argument("--verify", choices=["epic", "issues"], help="compare local drafts with approval")
    args = parser.parse_args()
    reading = args.action == "read"
    require(reading or not (args.session or args.verify), "Use --session and --verify only with read")
    if reading and not args.session:
        matches = [p.parent for p in ROOT.glob("session.*/decisions.json")
                   if json.loads(p.read_text()).get("epic_slug") == args.target]
        require(matches, "No matching walkthrough")
        require(len(matches) == 1, f"Select one session: {[p.name for p in matches]}")
        directory = matches[0]
    else:
        directory = args.session if reading else Path(args.target)
    directory = directory.resolve()
    require(directory.parent == ROOT and directory.name.startswith("session."), "Wrong project or session")
    path = directory / "decisions.json"
    require(path.is_file() and not path.is_symlink(), "Missing or invalid decisions.json")
    plan = json.loads(path.read_text())
    if reading:
        require(plan["epic_slug"] == args.target, "Wrong walkthrough for this epic")
    approval = plan.pop("approval", {})
    validate(plan)
    digest = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    if reading:
        require(approval == {"approved": digest}, "Missing or stale approval. Resume walk-me-through.")
        if args.verify:
            verify_drafts(plan, args.verify)
            print("Verified", args.verify, "against", directory)
            return
        plan["decisions"] = [d for d in plan["decisions"] if d["status"] == "confirmed"]
        print(directory)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return
    if args.action == "approve":
        require(approval == {"presented": digest}, "Plan changed or was never presented. Present again.")
        plan["approval"] = {"approved": digest}
    else:
        plan["approval"] = {"presented": digest}
    tmp = directory / "decisions.json.tmp"
    tmp.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)
    print(directory, plan["epic_slug"], args.action)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise SystemExit(f"Cannot use walkthrough. Check the session: {error}")
