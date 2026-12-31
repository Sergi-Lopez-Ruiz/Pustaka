"""Shared chapter selection, titles and paths. Run in the book directory."""
import json
import os
import re
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
ROOT = Path.cwd()
CUSTOM = ROOT / "custom"
CONFIG = json.loads((ROOT / "book.json").read_text(encoding="utf-8"))
SEO = json.loads((ROOT / "seo.json").read_text(encoding="utf-8"))
EDITIONS = CONFIG.get("editions", {})
ACTIVE = os.environ.get("PUSTAKA_EDITION") or CONFIG.get("version")
DOCS = ROOT / (EDITIONS[ACTIVE] if EDITIONS else "docs")
ARCHIVE = f"v{ACTIVE}" if EDITIONS and ACTIVE != CONFIG["version"] else ""
SITE = ROOT / "_site" / ARCHIVE
MANIFEST = ROOT / "dist" / (f"manifest-{ARCHIVE}.json" if ARCHIVE else "manifest.json")
DEFAULT_LANG = CONFIG["default_language"]
LANGS = list(dict.fromkeys(CONFIG["languages"]))
if DEFAULT_LANG not in LANGS or not all(re.fullmatch("[a-z]{2}", l) for l in LANGS):
    raise ValueError("Check languages and default_language in book.json")
if not re.fullmatch(r"[a-zA-Z0-9_-]+", CONFIG["edition_prefix"]):
    raise ValueError("Invalid edition_prefix")
PARTS = CONFIG["presentation"]
GROUPS = CONFIG["chapter_groups"]


def find_logo() -> Path:
    for logo in (ROOT / "logo.png", CUSTOM / "assets/logo.png", DOCS / "assets/logo.png"):
        if logo.is_file() and logo.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            return logo
    raise FileNotFoundError("Expected a PNG logo in the book directory")


def part_title(lang: str, section: int) -> str:
    numeral = ("I", "II", "III", "IV", "V")[section-1]
    return f"{numeral} · {PARTS[lang]['parts'][section-1]}"


def route(num: int) -> str:
    """Stable URLs; 0 is reserved for acknowledgements, 00 for prologue."""
    return "0" if num == -1 else f"{num:02d}"


def group(num: int) -> int:
    for part, lo, hi in GROUPS:
        if lo <= num <= hi:
            return part
    raise ValueError(f"Chapter number {num:02d} is outside the established structure")


def discover(lang: str) -> dict[int, Path]:
    """Recognise chapters by their numeric prefix, including localized 0-acknowledgements."""
    result: dict[int, Path] = {}
    for path in sorted((DOCS / lang).glob("*.md")):
        if re.match(r"^0[-_].+\.md$", path.name):
            if -1 in result:
                raise ValueError(f"Multiple acknowledgement files for {lang}: {result[-1]} and {path}")
            result[-1] = path
            continue
        match = re.match(r"^(\d{2})[-_]", path.name)
        if not match:
            if path.name != "agradecimientos.md":
                print(f"Note: ignoring unnumbered Markdown: {path.relative_to(ROOT)}", file=sys.stderr)
            continue
        number = int(match.group(1))
        group(number)
        if number in result:
            raise ValueError(f"Duplicate chapter number {number:02d} for {lang}")
        result[number] = path
    legacy = DOCS / lang / "agradecimientos.md"
    if legacy.is_file():
        if -1 in result:
            raise ValueError(f"Both localized acknowledgements and legacy {legacy} exist. Delete the old one.")
        result[-1] = legacy
    return dict(sorted(result.items()))


def canonical_version(raw: str) -> str:
    """Use V0.1.0 on the book even when GitHub tags are lowercase v0.1.0."""
    value = (raw or "").strip() or CONFIG.get("version", "V0.1.0")
    matched = re.fullmatch(r"[vV](\d+)\.(\d+)\.(\d+)", value)
    if matched:
        return "V" + ".".join(matched.groups())
    return value


