"""Generate editions for the book in the working directory."""
import argparse
import json
import re
import os
from pathlib import Path
import subprocess
import sys

ENGINE = Path(__file__).resolve().parent
steps = {"books": "edition.py", "web": "website.py", "verify": "verify_downloads.py",
         "discussions": "sync_discussions.py"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", nargs="?", choices=["build", *steps], default="build",
                        help="build = books + web + verify. Only discussions writes to GitHub.")
    parser.add_argument("--version", help="Book and website version, e.g. v1.2.0")
    args = parser.parse_args()
    if not Path("book.json").is_file():
        parser.error("Run from the book root containing book.json")
    env = os.environ.copy()
    if args.version:
        env.update(BOOK_VERSION=args.version, SITE_VERSION=args.version)
    plan = ("books", "web", "verify") if args.step == "build" else (args.step,)
    config = json.loads(Path("book.json").read_text(encoding="utf-8"))
    editions = config.get("editions", {})
    if editions:
        if config["version"] not in editions:
            parser.error("version must identify the default edition")
        for version, folder in editions.items():
            source = Path(folder).resolve()
            if not re.fullmatch(r"[0-9]+[.][0-9]+", version) or not (
                source.is_relative_to(Path.cwd()) and source.is_dir()
            ):
                parser.error(f"Invalid edition {version} or source {folder}")
    # Rebuild the root before generating any nested archive. Discussions
    # retain their existing language and chapter identifiers across editions.
    order = [config["version"]] if editions else [None]
    order.extend(v for v in editions if v not in order)
    for name in plan:
        for version in (order[:1] if name == "discussions" else order):
            child = env.copy()
            if version:
                child.update(PUSTAKA_EDITION=version, BOOK_VERSION=version, SITE_VERSION=version)
            subprocess.run([sys.executable, str(ENGINE / steps[name])], check=True, env=child)


if __name__ == "__main__":
    main()
