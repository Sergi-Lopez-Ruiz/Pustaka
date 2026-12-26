"""Generate editions for the book in the working directory."""
import argparse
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
    for name in plan:
        subprocess.run([sys.executable, str(ENGINE / steps[name])], check=True, env=env)


if __name__ == "__main__":
    main()
