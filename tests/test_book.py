"""Offline checks. Run from a book root with python ../Pustaka/tests/test_book.py."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import project
import website
import sync_discussions as sync


class BookTests(unittest.TestCase):
    def test_inventory(self):
        for lang, pages in website.collect().items():
            self.assertEqual(list(pages), list(project.discover(lang)))
            for n, doc in pages.items():
                self.assertIn(f"part{project.group(n)}", website.UI[lang])
                self.assertTrue(doc["title"])
        self.assertEqual(project.route(-1), "0")
        self.assertEqual(project.route(0), "00")

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as td, patch.object(project, "DOCS", Path(td)):
            folder = Path(td) / project.DEFAULT_LANG
            folder.mkdir()
            for name in ("01-a.md", "01_b.md"):
                (folder / name).write_text("# A")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                project.discover(project.DEFAULT_LANG)

    def test_existing_threads(self):
        repo = project.CONFIG["repo_url"].removeprefix("https://github.com/")
        pages = website.collect()
        marker = project.CONFIG.get("discussion_marker", "pustaka-chapter")
        keys = [f"{lang}/{project.route(n)}" for lang in pages for n in pages[lang]]
        threads = [{"body": f"<!-- {marker}:{key} -->",
                    "url": f"https://github.com/{repo}/discussions/{i}"}
                   for i, key in enumerate(keys, 1)]
        response = {"repository": {"id": "test", "discussionCategories": {
            "nodes": [{"id": "sample", "name": sync.CATEGORY_NAME}]},
            "discussions": {"nodes": threads, "pageInfo": {"hasNextPage": False}}}}
        with (tempfile.TemporaryDirectory() as td,
              patch.object(sync, "ROOT", Path(td)),
              patch.object(sync, "graphql", return_value=response) as query,
              patch.object(sync, "create_with_retry", side_effect=AssertionError),
              patch.dict(os.environ, GITHUB_REPOSITORY=repo, GITHUB_TOKEN="offline",
                         REQUIRE_DISCUSSIONS="1"), redirect_stdout(io.StringIO())):
            sync.sync()
            query.assert_called_once()
            result = json.loads((Path(td) / "dist/discussions.json").read_text())
            with patch.object(website, "DISCUSSIONS", result):
                website.verify_discussions(pages)
                for key, thread in zip(keys, threads):
                    lang, num = key.split("/")
                    self.assertEqual(result["pages"][lang][num], thread["url"])


if __name__ == "__main__":
    unittest.main()
