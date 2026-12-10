#!/usr/bin/env python3
"""Create a skeleton curated page (used by ingest and directly). Stdlib only."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from okf_common import (
    atomic_write_text,
    git_commit_paths,
    now_iso,
    slugify,
    vault_root,
)

PAGE_TYPES = {"Source", "Concept", "Entity", "Note"}


def page_path_for(root: Path, directory: str, slug: str) -> Path:
    return root / "curated" / directory / f"{slug}.md"


def skeleton_body(title: str, raw_rel: str | None) -> str:
    raw_line = f"- [{raw_rel}](/{raw_rel.lstrip('/')})" if raw_rel else ""
    return (
        f"# {title}\n\n"
        "## Summary\n\n"
        "TODO: summarize this source in your own words.\n\n"
        "## Key points\n\n"
        "- TODO\n\n"
        "## Open questions\n\n"
        "- TODO\n\n"
        "## Raw source\n\n"
        f"{raw_line}\n"
    )


def render_skeleton(
    *,
    page_type: str,
    title: str,
    resource: str | None,
    source_id: str,
) -> str:
    ts = now_iso()
    src_lines = ""
    if resource:
        src_lines = (
            "sources:\n"
            f"  - id: {source_id}\n"
            f"    resource: {resource}\n"
            f"    title: {title}\n"
        )
    body = skeleton_body(title, resource)
    return (
        "---\n"
        f"type: {page_type}\n"
        f"title: {title}\n"
        f"description: {title} — pending summary.\n"
        "tags:\n"
        "  - source\n"
        f"{src_lines}"
        "generated:\n"
        "  by: okf-wiki\n"
        f"  at: {ts}\n"
        "---\n\n"
        f"{body}"
    )


def create_page(
    root: Path,
    *,
    page_type: str,
    title: str,
    directory: str = "sources",
    slug: str | None = None,
    resource: str | None = None,
) -> tuple[Path | None, str]:
    """Create a skeleton page. Returns (path, status) where status is
    'created' | 'exists'. Never overwrites an existing page."""
    slug = slugify(slug or title)
    target = page_path_for(root, directory, slug)

    if target.exists():
        return target, "exists"

    target.parent.mkdir(parents=True, exist_ok=True)
    source_id = slug
    target.write_text(
        render_skeleton(
            page_type=page_type,
            title=title,
            resource=resource,
            source_id=source_id,
        ),
        encoding="utf-8",
    )
    return target, "created"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Create a skeleton curated page"
    )
    ap.add_argument("title", help="Page title")
    ap.add_argument(
        "--type",
        default="Source",
        choices=sorted(PAGE_TYPES),
        help="Page type (default: Source)",
    )
    ap.add_argument(
        "--dir",
        default="sources",
        help="Directory under curated/ (default: sources)",
    )
    ap.add_argument("--slug", default=None, help="Filename slug")
    ap.add_argument(
        "--from-raw",
        default=None,
        help="Vault-absolute raw path (e.g. /raw/foo-abc12345.md) to cite as provenance",
    )
    ap.add_argument("--vault", default=None, help="Vault path")
    ap.add_argument("--no-index", action="store_true")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    root = (
        Path(args.vault).expanduser().resolve()
        if args.vault
        else vault_root()
    )

    if not root.is_dir():
        print(f"Vault not found: {root}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            f"[dry-run] create curated/{args.dir}/"
            f"{slugify(args.slug or args.title)}.md ({args.type})"
        )
        return 0

    path, status = create_page(
        root,
        page_type=args.type,
        title=args.title,
        directory=args.dir,
        slug=args.slug,
        resource=args.from_raw,
    )

    if status == "exists":
        print(f"Page already exists: {path}")
    else:
        print(f"Created {path}")

    index_before = {
        p: p.stat().st_mtime_ns
        for p in (root / "curated").rglob("index.md")
    } if (root / "curated").is_dir() else {}

    if not args.no_index:
        from okf_index import main as index_main

        old_argv = sys.argv
        try:
            sys.argv = ["okf_index.py", str(root)]
            rc = index_main()
        finally:
            sys.argv = old_argv
        if rc != 0:
            return rc

    if not args.no_commit:
        changed_indexes = [
            p
            for p in ((root / "curated").rglob("index.md") if (root / "curated").is_dir() else [])
            if p.stat().st_mtime_ns != index_before.get(p)
        ]
        rel = path.relative_to(root) if path else Path("curated")
        result = git_commit_paths(
            root,
            [rel] + [p.relative_to(root) for p in changed_indexes],
            f"create: {path.stem if path else args.title}",
        )
        print(
            "Committed."
            if result == "committed"
            else ("No Git commit created." if result == "clean" else "(git skipped)")
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
