#!/usr/bin/env python3
"""Restore an OKF Wiki vault from its Git remote. Stdlib only.

The disaster-recovery entry point: on a fresh machine, after the installer
is cloned, `okf restore` brings the knowledge base back from the private
vault remote. If no remote is configured, it produces a fresh local vault
instead, so the command always yields a usable wiki or a clear error.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from okf_common import vault_root

# Machine-local state that must never be restored from a remote checkout.
DEVICE_LOCAL = (".okf-wiki/config.yaml",)


def _run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    result = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        check=False,
    )
    output = (result.stdout + result.stderr).strip()
    return result.returncode, output


def _git_available() -> bool:
    code, _ = _run(["git", "--version"])
    return code == 0


def _repo_state(root: Path) -> str:
    """Classify the target directory for restore planning."""
    if not root.exists():
        return "absent"
    if (root / ".git").is_dir():
        code, _ = _run(
            ["git", "-C", str(root), "remote", "get-url", "origin"]
        )
        return "repo_with_origin" if code == 0 else "repo_no_origin"
    if any(root.iterdir()):
        return "non_git_nonempty"
    return "non_git_empty"


def _default_branch(root: Path) -> str:
    code, output = _run(
        ["git", "-C", str(root), "symbolic-ref", "--short", "HEAD"]
    )
    if code == 0 and output:
        return output.strip()
    return "main"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Restore a vault from its Git remote (or create a fresh one)"
    )
    ap.add_argument(
        "vault_dir",
        nargs="?",
        default=None,
        help="Vault directory (defaults to OKF_WIKI_VAULT)",
    )
    ap.add_argument(
        "--remote",
        default=None,
        help="Vault Git remote URL to clone/fetch from "
        "(default: the existing 'origin' of the target, if any)",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the planned steps without changing anything",
    )
    args = ap.parse_args()

    if args.vault_dir:
        root = Path(args.vault_dir).expanduser().resolve()
    else:
        root = vault_root()

    if not _git_available():
        print("ERROR: git is required for restore but was not found.")
        return 1

    state = _repo_state(root)
    remote = args.remote

    if state == "repo_with_origin" and not remote:
        code, remote = _run(
            ["git", "-C", str(root), "remote", "get-url", "origin"]
        )
        remote = remote.strip()

    print(f"Target vault: {root}")
    print(f"State: {state}")
    print(f"Remote: {remote or '(none)'}")

    if state == "non_git_nonempty":
        print(
            "ERROR: target exists, is not a Git repository, and is not empty.\n"
            "Refusing to touch it. Move it aside or choose another path."
        )
        return 1

    plan: list[tuple[str, list[str]]] = []

    if state == "absent":
        if remote:
            plan.append(("clone", ["git", "clone", remote, str(root)]))
        else:
            plan.append(
                (
                    "init",
                    [
                        sys.executable,
                        str(Path(__file__).resolve().parent / "okf_init.py"),
                        str(root),
                    ],
                )
            )
    elif state == "non_git_empty":
        root.mkdir(parents=True, exist_ok=True)
        if remote:
            plan.append(("fetch", ["git", "-C", str(root), "init", "-q"]))
            plan.append(
                (
                    "fetch",
                    [
                        "git",
                        "-C",
                        str(root),
                        "remote",
                        "add",
                        "origin",
                        remote,
                    ],
                )
            )
            plan.append(
                ("fetch", ["git", "-C", str(root), "fetch", "origin"])
            )
            plan.append(
                (
                    "fetch",
                    [
                        "git",
                        "-C",
                        str(root),
                        "checkout",
                        "-B",
                        "main",
                        "origin/main",
                    ],
                )
            )
        else:
            plan.append(
                (
                    "init",
                    [
                        sys.executable,
                        str(Path(__file__).resolve().parent / "okf_init.py"),
                        str(root),
                    ],
                )
            )
    elif state == "repo_no_origin":
        if not remote:
            print(
                "ERROR: target is a Git repository without 'origin' and no "
                "--remote was given."
            )
            return 1
        plan.append(
            ("fetch", ["git", "-C", str(root), "remote", "add", "origin", remote])
        )
        plan.append(("fetch", ["git", "-C", str(root), "fetch", "origin"]))
        plan.append(
            (
                "fetch",
                [
                    "git",
                    "-C",
                    str(root),
                    "checkout",
                    "-B",
                    "main",
                    "origin/main",
                ],
            )
        )
    else:  # repo_with_origin
        if remote and remote != (
            _run(["git", "-C", str(root), "remote", "get-url", "origin"])[1].strip()
        ):
            plan.append(
                (
                    "fetch",
                    ["git", "-C", str(root), "remote", "set-url", "origin", remote],
                )
            )
        plan.append(("fetch", ["git", "-C", str(root), "fetch", "--prune", "origin"]))
        branch = _default_branch(root)
        upstream_ok = _run(
            [
                "git",
                "-C",
                str(root),
                "rev-parse",
                "--verify",
                "--quiet",
                f"{branch}@{{upstream}}",
            ]
        )[0] == 0
        if upstream_ok:
            plan.append(
                (
                    "fetch",
                    [
                        "git",
                        "-C",
                        str(root),
                        "merge",
                        "--ff-only",
                        f"origin/{branch}",
                    ],
                )
            )
        else:
            plan.append(
                (
                    "fetch",
                    [
                        "git",
                        "-C",
                        str(root),
                        "checkout",
                        "-B",
                        branch,
                        f"origin/{branch}",
                    ],
                )
            )

    print()
    print("Plan:")
    for label, cmd in plan:
        print(f"  [{label}] {' '.join(cmd)}")
    print("  [verify] okf lint + okf status on the restored vault")
    print()

    if args.dry_run:
        print("Dry run: nothing was changed.")
        return 0

    for label, cmd in plan:
        code, output = _run(cmd)
        if code != 0:
            print(f"ERROR: step [{label}] failed (exit {code}):")
            if output:
                print(output)
            return 1
        if output:
            print(output)

    # Verification: the restored vault must pass its own health checks.
    lint_script = Path(__file__).resolve().parent / "okf_lint.py"
    lint_code, lint_out = _run(
        [sys.executable, str(lint_script), "--vault", str(root)]
    )
    print()
    print(lint_out or "(lint: no output)")

    status = subprocess.run(
        ["git", "-C", str(root), "status", "--short", "--branch"],
        capture_output=True,
        text=True,
        check=False,
    )
    print()
    print("Git state after restore:")
    print(status.stdout.rstrip() or "(clean)")

    if lint_code != 0:
        print(
            "WARNING: restored vault does not pass lint (see problems above). "
            "The checkout itself is intact; review the reported issues before "
            "editing."
        )
        return 1

    print()
    print(f"Restore OK: {root}")
    if state in ("absent", "non_git_empty", "repo_no_origin") and not remote:
        print(
            "Note: no remote was configured, so this is a fresh local vault "
            "rather than a restored copy."
        )
    print("Next steps for desktop use:")
    print("  1. Clone/copy the installer (okf-wiki-install) next to this vault.")
    print("  2. Open the vault folder in Obsidian (File > Open folder as vault).")
    print("  3. Daily edits: commit small and push; run `okf lint` before pushing.")
    print(
        "  4. Never edit .okf-wiki/config.yaml on two machines at once - it is "
        "machine-local and gitignored."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
