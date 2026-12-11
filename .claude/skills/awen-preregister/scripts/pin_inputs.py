#!/usr/bin/env python3
"""Pin experiment inputs by the SHA-256 of their committed git blobs.

Usage (run inside an awen checkout):
  python pin_inputs.py awen-spec/hardware_assumptions.yaml awen-models/results/conversions-per-token/results.json
  python pin_inputs.py --rev origin/main --markdown <paths...>

Why committed blobs: the registration pins what is in git. On Windows with core.autocrlf=true the working-tree
file has CRLF line endings and hashes differently from the blob; `git show REV:path` gives the stored bytes.
Prints the base commit too. Exit code 1 if any path is missing at that revision.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+")
    p.add_argument("--rev", default="HEAD")
    p.add_argument("--markdown", action="store_true", help="print a table for the Inputs (pinned) section")
    a = p.parse_args(argv)

    base = git("rev-parse", a.rev).decode().strip()
    rows, missing = [], 0
    for path in a.paths:
        try:
            blob = git("show", f"{a.rev}:{path}")
        except subprocess.CalledProcessError:
            print(f"missing at {a.rev}: {path}", file=sys.stderr)
            missing += 1
            continue
        rows.append((path, hashlib.sha256(blob).hexdigest(), len(blob)))

    if a.markdown:
        print(f"SHA-256 of the committed blob (line endings as stored in git), base commit `{base[:7]}`:\n")
        print("| Input | Path | SHA-256 |\n| --- | --- | --- |")
        for path, h, _ in rows:
            print(f"| <name> | `{path}` | `{h}` |")
    else:
        print(f"base {a.rev} = {base}")
        for path, h, n in rows:
            print(f"{h}  {path}  ({n} bytes)")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
