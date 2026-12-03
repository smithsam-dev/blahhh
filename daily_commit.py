#!/usr/bin/env python3
"""Create a normal Git commit from already-staged work.

This helper never creates empty commits or changes commit dates.
Run it after staging the real files you worked on:
    python daily_commit.py "Describe the work you completed"
"""
from __future__ import annotations

import argparse
import subprocess
import sys


def run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", help="commit message describing real work")
    args = parser.parse_args()

    if not run_git("rev-parse", "--show-toplevel").returncode == 0:
        print("Run this command from inside a Git repository.", file=sys.stderr)
        return 2

    staged = run_git("diff", "--cached", "--quiet")
    if staged.returncode == 0:
        print("No staged changes. Stage the files you actually worked on first.", file=sys.stderr)
        return 1
    if staged.returncode != 1:
        print(staged.stderr.strip() or "Could not inspect staged changes.", file=sys.stderr)
        return 2

    commit = run_git("commit", "-m", args.message)
    if commit.returncode:
        print(commit.stderr.strip() or "Git commit failed.", file=sys.stderr)
        return commit.returncode

    print(commit.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
