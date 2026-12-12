#!/usr/bin/env python3
"""Inventory an explicit migration source for an OKF Wiki vault. Stdlib only.

The user names the source path explicitly — this tool never scans the host
for candidate knowledge bases. Default mode is a read-only inventory
(dry run): it classifies Markdown files into raw-eligible sources and
curated-page candidates and reports what a migration would do. With --plan
it writes that classification as a reviewable JSON plan. Only after the
user reviews the plan and passes it back with --yes does anything change:
raw-eligible files are ingested via okf_ingest (immutable, hash-named,
duplicate-detected), and each curated candidate is dropped as a converted
curation skeleton (content verbatim, REVIEW marker, legacy metadata kept).
Old-system files (README/SCHEMA/index/log of the source) are inventoried
but never converted — they describe the old system's behavior, which this
project replaces.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from okf_common import parse_frontmatter, render_markdown, slugify, vault_root

# Source-repo files that describe the OLD system (config/behavior), not
# knowledge. They are inventoried but never converted or ingested.
SYSTEM_FILES = {"readme.md", "schema.md", "index.md", "log.md"}
RAW_DIR_NAMES = {"raw", "sources", "attachments"}
SKIP_DIR_NAMES = {".git", ".obsidian", "graphify-out", "node_modules"}

TYPE_MAP = {
    "concept": "Concept",
    "note": "Note",
    "entity": "Entity",
    "game": "Note",
    "source": "Source",
}

TARGET_DIR_MAP = {
    "concepts": "concepts",
    "entities": "entities",
    "games": "notes",
    "notes": "notes",
    "projects": "notes",
    "lists": "notes",
    "queries": "notes",
    "reviews": "notes",
    "comparisons": "notes",
}


def _classify(md_files: list[Path], source_root: Path) -> dict[str, list[str]]:
    raw_eligible: list[str] = []
    curated: list[str] = []
    system: list[str] = []

    for p in md_files:
        try:
            rel = str(p.relative_to(source_root))
        except ValueError:
            rel = str(p)

        parts = {part.lower() for part in p.parts}
        name = p.name.lower()

        if name in SYSTEM_FILES:
            system.append(rel)
        elif parts & RAW_DIR_NAMES:
            raw_eligible.append(rel)
        else:
            curated.append(rel)

    return {"raw": raw_eligible, "curated": curated, "system": system}


def _iter_markdown(source: Path) -> list[Path]:
    if source.is_file():
        return [source]
    return sorted(
        p
        for p in source.rglob("*.md")
        if not any(part in SKIP_DIR_NAMES for part in p.parts)
    )


def _inventory(args, root: Path) -> int:
    source = Path(args.source).expanduser().resolve()
    if not source.exists():
        print(f"Source not found: {source}", file=sys.stderr)
        return 1

    md_files = _iter_markdown(source)
    classes = _classify(md_files, source)

    print(f"Migration source: {source}")
    print(f"Vault: {root}")
    print()
    print(f"Markdown files: {len(md_files)}")
    print(f"  raw-eligible (under raw/, sources/, attachments/): {len(classes['raw'])}")
    for rel in classes["raw"]:
        print(f"    - {rel}")
    print(f"  curated candidates: {len(classes['curated'])}")
    for rel in classes["curated"]:
        print(f"    - {rel}")
    print(f"  old-system files (inventoried, never converted): {len(classes['system'])}")
    for rel in classes["system"]:
        print(f"    - {rel}")

    if args.plan:
        plan = {"source": str(source), "vault": str(root), **classes}
        Path(args.plan).write_text(
            json.dumps(plan, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"\nPlan written: {args.plan}")
        print("Review it, then run again with --yes <plan-path> to execute.")
    else:
        print("\nDry run: nothing was changed. Use --plan to save a reviewable plan.")
    return 0


def _execute(args, root: Path) -> int:
    plan_path = Path(args.yes).expanduser().resolve()
    if not plan_path.is_file():
        print(f"Plan not found: {plan_path}", file=sys.stderr)
        return 1
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"Plan is not valid JSON: {e}", file=sys.stderr)
        return 1

    for key in ("source", "raw", "curated"):
        if key not in plan:
            print(f"Plan missing required key: {key}", file=sys.stderr)
            return 1

    source = Path(plan["source"]).expanduser().resolve()
    if not source.exists():
        print(f"Plan source no longer exists: {source}", file=sys.stderr)
        return 1

    scripts_dir = Path(__file__).resolve().parent
    errors = 0

    print(f"Executing reviewed plan: {plan_path}")
    print(f"  raw files to ingest: {len(plan['raw'])}")
    print(f"  curated conversions: {len(plan['curated'])}")
    print()

    for rel in plan["raw"]:
        src = source / rel
        if not src.is_file():
            print(f"ERROR: planned raw file missing: {src}", file=sys.stderr)
            errors += 1
            continue
        argv = [sys.executable, str(scripts_dir / "okf_ingest.py"), str(src), "--vault", str(root)]
        if args.no_commit:
            argv.append("--no-commit")
        print(f"--- ingest {rel}")
        result = subprocess.run(argv, capture_output=True, text=True, check=False)
        output = (result.stdout + result.stderr).strip()
        if output:
            print(output)
        if result.returncode != 0:
            errors += 1

    converted: list[Path] = []
    for rel in plan["curated"]:
        src = source / rel
        if not src.is_file():
            print(f"ERROR: planned curated file missing: {src}", file=sys.stderr)
            errors += 1
            continue
        try:
            converted_rel = _convert_one(source, rel, root)
        except Exception as e:  # noqa: BLE001 — report, keep migrating
            print(f"ERROR converting {rel}: {e}", file=sys.stderr)
            errors += 1
            continue
        if converted_rel is None:
            print(f"--- SKIP existing: {rel}")
        else:
            converted.append(converted_rel)
            print(f"--- converted {rel} -> {converted_rel.relative_to(root)} (curation TODO)")

    if converted and not args.no_commit:
        commit = subprocess.run(
            ["git", "-C", str(root), "add", "-A", "--"] + [str(p.relative_to(root)) for p in converted]
            + ["log.md"],
            capture_output=True,
            text=True,
            check=False,
        )
        staged = subprocess.run(
            ["git", "-C", str(root), "diff", "--cached", "--quiet"],
            capture_output=True,
            check=False,
        )
        if commit.returncode == 0 and staged.returncode != 0:
            c = subprocess.run(
                ["git", "-C", str(root), "commit", "-qm",
                 "create: migrated legacy pages (curation TODOs)"],
                capture_output=True,
                text=True,
                check=False,
            )
            if c.returncode == 0:
                print("Committed migrated curated skeletons.")

    print()
    if errors == 0:
        print("Migration executed. Converted pages are curation TODOs:")
        print("  - curate each REVIEW-marked page (footnotes -> sources[].id, /raw/... links,")
        print("    normalize [[wikilinks]]), then: okf index && okf lint (must be 0) && commit.")
        return 0
    print(f"Migration finished with {errors} error(s) — review the log above.", file=sys.stderr)
    return 1


def _convert_one(source: Path, rel: str, root: Path) -> Path | None:
    """Convert one legacy page; returns the new path, or None if it exists."""
    src = source / rel
    text = src.read_text(encoding="utf-8", errors="replace")
    fm, body = parse_frontmatter(text)

    page_type = TYPE_MAP.get(str(fm.get("type", "note")).lower(), "Note")
    tags = fm.get("tags")
    tag_list = [str(t) for t in tags] if isinstance(tags, list) else []

    okf_fm: dict = {
        "type": page_type,
        "title": str(fm.get("title", src.stem.replace("-", " ").replace("_", " "))),
        "description": f"Migrated from {src.name}; curation pending.",
        "tags": ["migrated"] + tag_list,
        "status": "draft",
    }

    legacy = {
        k: v
        for k, v in fm.items()
        if k not in ("title", "type", "tags", "sources", "created", "updated", "status")
    }
    if legacy:
        okf_fm["legacy"] = legacy

    top = rel.split("/")[0].lower()
    dest_dir = TARGET_DIR_MAP.get(top, "notes")
    dest = root / "curated" / dest_dir / f"{slugify(src.stem)}.md"
    if dest.exists():
        return None

    todo = (
        "<!-- REVIEW\n"
        "status: attention\n"
        "comment: migrated page - not yet curated. Re-key footnotes to "
        "sources[].id, link /raw/... provenance, normalize [[wikilinks]].\n"
        "-->"
    )

    body = body.lstrip()
    converted_body = (
        f"{todo}\n\n# {okf_fm['title']}\n\n"
        f"> Migrated from `{rel}` (legacy wiki). Content below is preserved "
        "verbatim and not yet curated.\n\n"
        f"{body}\n"
    )

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render_markdown(okf_fm, converted_body), encoding="utf-8")
    return dest


def main() -> int:
    ap = argparse.ArgumentParser(
        description=(
            "Inventory (and optionally execute) a migration from an EXPLICIT "
            "source path. Never scans the host: the user names the source."
        )
    )
    ap.add_argument(
        "source",
        nargs="?",
        default=None,
        help="Explicit path to the migration source (dir or single .md file)",
    )
    ap.add_argument(
        "--vault",
        default=None,
        help="Vault path (defaults to OKF_WIKI_VAULT)",
    )
    ap.add_argument(
        "--plan",
        default=None,
        help="Write the migration plan as JSON to this path (dry run)",
    )
    ap.add_argument(
        "--yes",
        default=None,
        metavar="PLAN",
        help="Execute a previously reviewed plan (JSON from --plan)",
    )
    ap.add_argument(
        "--no-commit",
        action="store_true",
        help="Skip the automatic Git commits",
    )
    args = ap.parse_args()

    root = Path(args.vault).expanduser().resolve() if args.vault else vault_root()
    if not root.is_dir():
        print(f"Vault not found: {root}", file=sys.stderr)
        return 1

    if args.yes:
        return _execute(args, root)

    if not args.source:
        ap.error("source path is required (or pass --yes <plan>)")
    return _inventory(args, root)


if __name__ == "__main__":
    raise SystemExit(main())
