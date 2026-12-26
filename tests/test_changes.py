from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from changes import affects_book, decide


class Changes(unittest.TestCase):
    def test_selection(self):
        for p in ("edition.py", "website.py", "sync_discussions.py", "templates/header.tex",
                  "templates/epub.css", "templates/style.css", "images/logo.svg",
                  "logo.png", "ui.json", "requirements.txt", "assets/new.woff",
                  "templates/chapter.md", ".github/workflows/publish.yml"):
            self.assertTrue(affects_book(p), p)
        for p in ("README.md", "docs/manual.md", "tests/test_book.py", ".gitignore"):
            self.assertFalse(affects_book(p), p)

    def test_diff(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=Test", "-c",
                    "user.email=test@example.invalid", *args], cwd=root, text=True).strip()
            def commit():
                git("add", "-A")
                git("commit", "-qm", "test")
                return git("rev-parse", "HEAD")
            git("init", "-q", "-b", "main")
            (root/"README.md").write_text("a")
            first = commit()
            (root/"README.md").write_text("b")
            docs = commit()
            self.assertFalse(decide(first, docs, root)[0])
            (root/"mi logo.png").write_bytes(b"test")
            image = commit()
            self.assertTrue(decide(first, image, root)[0])
            (root/"mi logo.png").rename(root/"docs.md")
            renamed = commit()
            self.assertTrue(decide(image, renamed, root)[0])
            self.assertTrue(decide("", renamed, root)[0])
            self.assertTrue(decide("a"*40, renamed, root)[0])
            self.assertFalse(decide(first, first, root)[0])


if __name__ == "__main__":
    unittest.main()
