"""Run after a build, from a book with multiple complete editions."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project import CONFIG, EDITIONS, ROOT, LANGS


class Selector(HTMLParser):
    inside = False
    def handle_endtag(self, tag):
        if tag == "nav":
            self.inside = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'nav':
            self.inside = values.get('class') == 'editions'
        elif tag == 'a' and self.inside:
            self.links.append((values['href'], values.get('aria-current')))


@unittest.skipUnless(EDITIONS, 'Single edition')
class Editions(unittest.TestCase):
    def test_links(self):
        for version in EDITIONS:
            root = ROOT / '_site'
            if version != CONFIG['version']:
                root /= 'v' + version
            for lang in LANGS:
                home = root / lang
                self.assertTrue((home / 'index.html').is_file())
                for page in home.rglob('index.html'):
                    parser = Selector()
                    parser.links = []
                    parser.feed(page.read_text(encoding='utf-8'))
                    self.assertEqual(len(parser.links), len(EDITIONS))
                    self.assertEqual(sum(flag == 'true' for _,flag in parser.links), 1)
                    for url, flag in parser.links:
                        target = (page.parent / url / 'index.html').resolve()
                        self.assertTrue(target.is_file(), target)
                        self.assertEqual(flag == 'true', target == page)
                        expected = page.relative_to(root).parts
                        self.assertTrue(target.parts[-len(expected):] == expected or
                                        target.parts[-2:] == (lang, "index.html"))


if __name__ == '__main__':
    unittest.main()
