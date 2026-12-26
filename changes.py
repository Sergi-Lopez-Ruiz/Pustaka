"""Decide whether a Pustaka push can affect a generated edition."""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import re
import subprocess


def affects_book(path: str) -> bool:
    # Exclude only known non-production files. New templates, binaries,
    # scripts and dependency files trigger a build by default.
    p = PurePosixPath(path)
    if p.parts[0] in {"tests", ".github"}:
        return p.parts[:2] == (".github", "workflows")
    if path in {".gitignore", ".gitattributes", ".editorconfig"}:
        return False
    if len(p.parts) == 1 or p.parts[0] in {"docs", "guides"}:
        return p.suffix.lower() not in {".md", ".rst", ".adoc"}
    return True


def decide(before: str, after: str, root: Path) -> tuple[bool, str]:
    if not before or before == "0" * 40:
        return True, "Manual run or initial push"
    for rev in (before, after):
        if not re.fullmatch(r"[a-f0-9]{40}", rev):
            raise ValueError("Expected complete Git commit IDs")
    diff = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", before, after, "--"],
        cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if diff.returncode:
        # A forced update can make the old revision unreachable.
        return True, "Base revision unavailable. Rebuilding as a precaution."
    paths = [os.fsdecode(p) for p in diff.stdout.split(bytes([0])) if p]
    relevant = [p for p in paths if affects_book(p)]
    for p in paths:
        print("build" if affects_book(p) else "skip", ascii(p))
    return bool(relevant), f"{len(relevant)} relevant files out of {len(paths)}"


if __name__ == "__main__":
    build, reason = decide(os.environ.get("BEFORE", ""), os.environ["AFTER"],
                           Path(__file__).resolve().parent)
    print(reason)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print(f"build={str(build).lower()}", file=out)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print("**Rebuild**" if build else "**No rebuild**", "—", reason, file=out)
