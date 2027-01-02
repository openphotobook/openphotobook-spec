#!/usr/bin/env python3
"""Refresh origin/main and fail when the local main branch is behind it."""

from __future__ import annotations

import argparse
import subprocess
import sys


def git(root: str, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=root, text=True, capture_output=True, check=False
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-equal",
        action="store_true",
        help="also fail unless local main and origin/main have identical commits",
    )
    args = parser.parse_args()

    try:
        root = git(".", "rev-parse", "--show-toplevel")
        git(root, "fetch", "origin", "+refs/heads/main:refs/remotes/origin/main")
        local = git(root, "rev-parse", "--verify", "main^{commit}")
        remote = git(root, "rev-parse", "--verify", "origin/main^{commit}")
        behind_text, ahead_text = git(
            root, "rev-list", "--left-right", "--count", "origin/main...main"
        ).split()
        behind, ahead = int(behind_text), int(ahead_text)
    except (RuntimeError, ValueError) as exc:
        print(f"STOP: main/origin preflight could not verify state: {exc}", file=sys.stderr)
        return 2

    print(f"origin/main {remote}")
    print(f"local main   {local}")
    print(f"behind={behind} ahead={ahead}")
    if behind:
        print("STOP: integrate the current origin/main before merging work into local main.")
        return 1
    if args.require_equal and ahead:
        print("STOP: main is not fully synchronized; an authorized push and refresh are required.")
        return 1
    print("OK: local main is not behind origin/main.")
    if ahead:
        print("NOTE: local main has unpublished commits; do not report main and origin as equal.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
