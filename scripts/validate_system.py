#!/usr/bin/env python3
"""Validate the Untold Ledger multi-agent system.

Usage:
    python3 scripts/validate_system.py                 # validate configuration
    python3 scripts/validate_system.py --package SLUG  # also validate a production run's handoffs

Standard library only. Exit code 0 = all checks passed, 1 = failures.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MANAGER = "untold-manager"
SPECIALISTS = [
    "topic-researcher", "fact-checker", "topic-strategist", "audience-analyst",
    "hook-specialist", "documentary-writer", "storyboard-director",
    "visual-prompt-engineer", "thumbnail-director", "youtube-seo-specialist",
    "retention-editor", "quality-controller", "video-editor",
]
# Frontmatter fields supported by Claude Code subagent definitions.
SUPPORTED_AGENT_FIELDS = {
    "name", "description", "tools", "disallowedTools", "model", "permissionMode",
    "maxTurns", "skills", "mcpServers", "hooks", "memory", "background",
    "isolation", "color", "effort", "initialPrompt",
}
KNOWN_TOOLS = {
    "Read", "Write", "Edit", "Glob", "Grep", "Bash", "WebSearch", "WebFetch",
    "Skill", "NotebookEdit", "TodoWrite", "Agent", "Task",
}
# Tools that let an agent run arbitrary commands or publish; no agent gets them, except that
# the video-editor needs Bash to run the rendering studio (ffmpeg, python, the voice).
FORBIDDEN_TOOLS = {"Bash", "NotebookEdit"}
BASH_ALLOWED = {"video-editor"}
MODELS = {"sonnet", "opus", "haiku", "inherit", "fable"}
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
OUTPUT_DIRS = [
    "topic-research", "fact-checks", "scripts", "storyboards", "visual-prompts",
    "thumbnails", "seo", "final-packages", "quality-reports", "renders",
]
TEMPLATE_HEADER_KEYS = ["slug", "stage", "agent", "date", "inputs", "status"]
# Untold Ledger is exclusively a history documentary channel: the configuration must not
# position it as a mystery / finance / business / mixed-niche channel.
OFF_IDENTITY_TERMS = [
    "financial myster", "corporate scandal", "business failure", "true crime",
    "mixed-topic", "faceless", "photoreal reconstruction", "14–18 minutes", "2,100–2,700",
]
# Narration length for a genuine 40-50 minute documentary at ~150 wpm.
SCRIPT_WORDS_MIN, SCRIPT_WORDS_MAX = 6000, 7500
BANNED_PHRASES = [
    "little did they know", "in a world where", "buckle up", "let's dive in", "delve",
    "tapestry", "a testament to", "shrouded in mystery", "the rest is history",
    "the sands of time", "echoes through history",
]

failures: list[str] = []
passes = 0


def check(cond: bool, msg: str) -> bool:
    global passes
    if cond:
        passes += 1
    else:
        failures.append(msg)
    return cond


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    """Minimal YAML frontmatter parser for flat `key: value` pairs."""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line or line.startswith((" ", "\t")):
            return None  # nested YAML is not used by this project
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, m.group(2)


def split_tools(value: str) -> list[str]:
    """Split a tools string on commas that are not inside parentheses."""
    out, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def referenced_paths(body: str) -> set[str]:
    refs = set(re.findall(r"`((?:templates|\.claude/skills)/[A-Za-z0-9_./-]+\.md)`", body))
    return {r for r in refs if "<" not in r}


def validate_agents() -> None:
    agent_dir = os.path.join(ROOT, ".claude", "agents")
    files = sorted(glob.glob(os.path.join(agent_dir, "*.md")))
    names_on_disk = {os.path.basename(f)[:-3] for f in files}
    expected = {MANAGER, *SPECIALISTS}
    check(names_on_disk == expected,
          f"agents on disk {sorted(names_on_disk)} != expected {len(expected)} {sorted(expected)}")

    for path in files:
        fname = os.path.basename(path)[:-3]
        parsed = parse_frontmatter(read(path))
        if not check(parsed is not None, f"{fname}: missing or invalid frontmatter"):
            continue
        fm, body = parsed
        unknown = set(fm) - SUPPORTED_AGENT_FIELDS
        check(not unknown, f"{fname}: unsupported frontmatter fields {sorted(unknown)}")
        check(fm.get("name") == fname, f"{fname}: name '{fm.get('name')}' must match filename")
        check(re.fullmatch(r"[a-z][a-z0-9-]*", fm.get("name", "")) is not None,
              f"{fname}: name must be lowercase-hyphenated")
        check(len(fm.get("description", "")) >= 60, f"{fname}: description missing or too short")
        check(fm.get("model") in MODELS, f"{fname}: model '{fm.get('model')}' not one of {sorted(MODELS)}")
        if "color" in fm:
            check(fm["color"] in COLORS, f"{fname}: color '{fm['color']}' not supported")
        if not check("tools" in fm, f"{fname}: tools must be restricted explicitly"):
            continue
        tools = split_tools(fm["tools"])
        for t in tools:
            base = t.split("(")[0]
            check(base in KNOWN_TOOLS, f"{fname}: unknown tool '{t}'")
            forbidden = FORBIDDEN_TOOLS - ({"Bash"} if fname in BASH_ALLOWED else set())
            check(base not in forbidden, f"{fname}: forbidden tool '{base}' granted")
        delegators = [t for t in tools if t.split("(")[0] in ("Agent", "Task")]
        if fname == MANAGER:
            if check(len(delegators) == 1, f"{fname}: needs exactly one Agent(...) tool entry"):
                inner = re.search(r"\((.*)\)", delegators[0])
                allowed = {s.strip() for s in inner.group(1).split(",")} if inner else set()
                check(allowed == set(SPECIALISTS),
                      f"{fname}: delegation list {sorted(allowed)} != {len(SPECIALISTS)} specialists")
        else:
            check(not delegators, f"{fname}: specialists must not delegate (has {delegators})")
            check("Write" in tools, f"{fname}: needs Write to save its deliverable")
        for ref in referenced_paths(body):
            check(os.path.exists(os.path.join(ROOT, ref)), f"{fname}: references missing file {ref}")


def validate_skills() -> None:
    skill_dirs = sorted(d for d in glob.glob(os.path.join(ROOT, ".claude", "skills", "*")) if os.path.isdir(d))
    check(len(skill_dirs) >= 5, f"expected >= 5 skills, found {len(skill_dirs)}")
    for d in skill_dirs:
        name = os.path.basename(d)
        path = os.path.join(d, "SKILL.md")
        if not check(os.path.exists(path), f"skill {name}: SKILL.md missing"):
            continue
        parsed = parse_frontmatter(read(path))
        if not check(parsed is not None, f"skill {name}: invalid frontmatter"):
            continue
        fm, body = parsed
        check(fm.get("name") == name, f"skill {name}: name '{fm.get('name')}' must match directory")
        check(len(fm.get("description", "")) >= 40, f"skill {name}: description too short")
        for ref in referenced_paths(body):
            check(os.path.exists(os.path.join(ROOT, ref)), f"skill {name}: references missing file {ref}")


def config_files() -> list[str]:
    paths = ["CLAUDE.md", "WORKFLOW.md", "README.md"]
    paths += glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md"), recursive=False)
    paths += glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))
    paths += glob.glob(os.path.join(ROOT, "templates", "*.md"))
    return [p if os.path.isabs(p) else os.path.join(ROOT, p) for p in paths]


def validate_identity() -> None:
    """Every config file must fit the history-documentary identity."""
    for path in config_files():
        if not os.path.exists(path):
            continue
        text = read(path).lower()
        rel = os.path.relpath(path, ROOT)
        hits = [t for t in OFF_IDENTITY_TERMS if t in text]
        # The validator's own term list is quoted in CLAUDE.md's "not a ... channel" line.
        if rel == "CLAUDE.md":
            hits = [h for h in hits if h not in ("mixed-topic", "true crime")]
        check(not hits, f"identity: {rel} contains off-identity wording {hits}")
    claude = read(os.path.join(ROOT, "CLAUDE.md")).lower()
    for must in ["history documentary", "40–50 minutes", "chronological", "public-domain paintings", "parchment atlas", "next episode"]:
        check(must in claude, f"identity: CLAUDE.md must state '{must}'")
    agent_dir = os.path.join(ROOT, ".claude", "agents")
    for path in glob.glob(os.path.join(agent_dir, "*.md")):
        parsed = parse_frontmatter(read(path))
        if parsed:
            desc = parsed[0].get("description", "").lower()
            check("history" in desc, f"identity: {os.path.basename(path)} description must mention history")


def validate_structure() -> None:
    for f in ["CLAUDE.md", "WORKFLOW.md", "README.md", ".gitignore", ".claude/settings.json"]:
        check(os.path.exists(os.path.join(ROOT, f)), f"missing {f}")
    for d in OUTPUT_DIRS:
        check(os.path.isdir(os.path.join(ROOT, "output", d)), f"missing output/{d}/")
    try:
        settings = json.loads(read(os.path.join(ROOT, ".claude", "settings.json")))
        deny = settings.get("permissions", {}).get("deny", [])
        check(any(".env" in d for d in deny), "settings.json must deny .env access")
    except (OSError, ValueError) as exc:
        check(False, f".claude/settings.json invalid: {exc}")
    gi = read(os.path.join(ROOT, ".gitignore")) if os.path.exists(os.path.join(ROOT, ".gitignore")) else ""
    check(".env" in gi and "secrets/" in gi, ".gitignore must exclude .env and secrets/")
    for t in sorted(glob.glob(os.path.join(ROOT, "templates", "*.md"))):
        name = os.path.basename(t)
        if name == "delegation-brief.md":
            continue
        parsed = parse_frontmatter(read(t))
        ok = parsed is not None and all(k in parsed[0] for k in TEMPLATE_HEADER_KEYS)
        check(ok, f"template {name}: missing metadata header keys {TEMPLATE_HEADER_KEYS}")


# ---------------------------------------------------------------- package checks
PACKAGE_FILES = [
    "topic-research/{s}/research-dossier.md",
    "fact-checks/{s}/fact-check-report.md",
    "scripts/{s}/story-architecture.md",
    "scripts/{s}/audience-analysis.md",
    "scripts/{s}/hooks.md",
    "scripts/{s}/script-v1.md",
    "fact-checks/{s}/script-claim-audit.md",
    "storyboards/{s}/storyboard.md",
    "visual-prompts/{s}/visual-prompts.md",
    "thumbnails/{s}/thumbnail-concepts.md",
    "seo/{s}/seo-metadata.md",
    "quality-reports/{s}/retention-audit.md",
    "quality-reports/{s}/qc-report.md",
    "final-packages/{s}/PIPELINE-STATUS.md",
    "final-packages/{s}/production-package.md",
    "final-packages/{s}/APPROVAL.md",
]
CLAIM_RE = re.compile(r"\bC-\d{3}\b")


def latest_script(slug: str) -> str | None:
    paths = glob.glob(os.path.join(ROOT, "output", "scripts", slug, "script-v*.md"))
    def ver(p: str) -> int:
        m = re.search(r"script-v(\d+)\.md$", p)
        return int(m.group(1)) if m else -1
    return max(paths, key=ver) if paths else None


def narration_text(script: str) -> str:
    """Spoken narration only: drop frontmatter, headings, bracketed notes, tables and Sources."""
    parsed = parse_frontmatter(script)
    body = parsed[1] if parsed else script
    body = re.split(r"^## Sources\b", body, flags=re.M)[0]
    body = re.split(r"^---\s*$", body, maxsplit=1, flags=re.M)[-1] if "## Change log" in body else body
    lines = [l for l in body.splitlines()
             if l.strip() and not l.lstrip().startswith(("#", "|", "**", "[")) and l.strip() != "---"]
    return re.sub(r"\[[^\]]*\]", "", "\n".join(lines))


def validate_package(slug: str) -> None:
    out = os.path.join(ROOT, "output")
    for rel in PACKAGE_FILES:
        path = os.path.join(out, rel.format(s=slug))
        if not check(os.path.exists(path), f"package: missing output/{rel.format(s=slug)}"):
            continue
        if rel.endswith(("PIPELINE-STATUS.md", "APPROVAL.md", "production-package.md")):
            continue
        parsed = parse_frontmatter(read(path))
        check(parsed is not None and parsed[0].get("slug") == slug,
              f"package: {rel.format(s=slug)} header missing or slug != {slug}")

    # Handoff check: every claim ID used in the final script exists in the ledger.
    ledger_text = "".join(read(p) for p in glob.glob(os.path.join(out, "fact-checks", slug, "*.md")))
    ledger_ids = set(CLAIM_RE.findall(ledger_text))
    check(len(ledger_ids) >= 60, f"package: claims ledger has only {len(ledger_ids)} IDs")
    script = latest_script(slug)
    if script:
        text = read(script)
        used = set(CLAIM_RE.findall(text))
        check(len(used) >= 60, f"package: final script uses only {len(used)} claim IDs")
        missing = sorted(used - ledger_ids)
        check(not missing, f"package: script claim IDs not in ledger: {missing}")
        check("[C-???]" not in text and "C-XXX" not in text, "package: placeholder claim IDs left in script")
        narration = narration_text(text)
        hits = [b for b in BANNED_PHRASES if b in narration.lower()]
        check(not hits, f"package: banned phrases in script: {hits}")
        words = len(narration.split())
        print(f"  Script narration: {words} words (~{words / 150:.0f} min at 150 wpm)")
        check(SCRIPT_WORDS_MIN <= words <= SCRIPT_WORDS_MAX,
              f"package: narration is {words} words; a 40-50 min documentary needs "
              f"{SCRIPT_WORDS_MIN}-{SCRIPT_WORDS_MAX}")
        closing = text.split("## NEXT EPISODE", 1)[1].split("## Sources", 1)[0] if "## NEXT EPISODE" in text else ""
        check("subscribe" in closing.lower(),
              "package: script must end with a '## NEXT EPISODE & CALL TO ACTION' section asking viewers to subscribe")
        check(len(re.findall(r"^## CHAPTER \d+", text, re.M)) >= 8,
              "package: script needs >= 8 '## CHAPTER N' headings")
    for rel in ["hooks.md", "story-architecture.md"]:
        p = os.path.join(out, "scripts", slug, rel)
        if os.path.exists(p):
            missing = sorted(set(CLAIM_RE.findall(read(p))) - ledger_ids)
            check(not missing, f"package: {rel} cites claim IDs not in ledger: {missing}")

    approval = os.path.join(out, "final-packages", slug, "APPROVAL.md")
    if os.path.exists(approval):
        check(re.search(r"Status:\s*\**\s*PENDING", read(approval)) is not None,
              "package: APPROVAL.md must remain Status: PENDING until the owner approves")
    qc = os.path.join(out, "quality-reports", slug, "qc-report.md")
    if os.path.exists(qc):
        m = re.search(r"Verdict:\s*\**\s*(PASS WITH NOTES|PASS|FAIL)", read(qc))
        check(m is not None, "package: qc-report.md has no recognizable verdict")
        if m:
            print(f"  QC verdict: {m.group(1)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--package", metavar="SLUG", help="also validate a production run for SLUG")
    args = ap.parse_args()
    validate_structure()
    validate_agents()
    validate_skills()
    validate_identity()
    if args.package:
        validate_package(args.package)
    print(f"Checks passed: {passes}")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
