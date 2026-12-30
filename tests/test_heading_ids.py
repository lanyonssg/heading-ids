"""Needs Lanyon: pip install -e path/to/lanyon"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from heading_ids import add_ids, after_render  # noqa: E402


class HeadingIdsTest(unittest.TestCase):
    def check(self, html, *ids):
        """Check the ids that are added to html, and that nothing else changes."""
        result = add_ids(html)
        for id_ in ids:
            self.assertIn(f' id="{id_}"', result)
            result = result.replace(f' id="{id_}"', "", 1)
        self.assertEqual(result, html)

    def test_kebab_case(self):
        for text, id_ in {
            "Getting Started": "getting-started",
            "What's new?": "whats-new",
            "A - B": "a-b",
            "Version 1.2": "version-1-2",
            "snake_case": "snake-case",
            "Q&amp;A": "q-a",
            "<a href='/x'>Set</a>up <code>&lt;b&gt;</code>": "setup-b",
            "Two<br>\nlines": "two-lines",
            "Über uns": "über-uns",
            "???": "section",
        }.items():
            with self.subTest(text):
                self.check(f"<h2>{text}</h2>", id_)

    def test_every_level(self):
        for n in range(1, 7):
            self.check(f"<h{n}>A</h{n}>", "a")
        self.check('<p>\n</p>\n <H2 class="x">A</H2>', "a")
        self.check("<header>A</header><hr><h7>A</h7>")

    def test_repeated(self):
        self.check("<h2>A</h2><h3>A</h3><h2>A</h2>", "a", "a-1", "a-2")

    def test_existing_ids(self):
        self.check('<h2 id="Mine">A</h2>')
        self.check('<h2>A</h2><h2 id="a">B</h2><p id="a-1"></p>', "a-2")

    def test_running_twice_changes_nothing(self):
        once = add_ids("<h2>A</h2><h2>A</h2>")
        self.assertEqual(add_ids(once), once)

    def test_not_headings(self):
        self.check("""<!-- <h2>A</h2> -->
<script>x = "<h2>A</h2>"</script>
<textarea><h2>A</h2></textarea>
<div title="<h2>A</h2>"></div>
<?php $a->b(); echo "<h2>A</h2>"; ?>
<h2>B</h2>""", "b")

    def test_only_html_output(self):
        for uri, changed in {"/a.html": True, "/docs/": True, "/a": True, "/a.php": True, "/v1.2/": True, "/v1.2": True,
                             "/x.js/": True, "/a.txt": False, "/a.js": False}.items():
            result = after_render({}, {"uri": uri}, "<h2>A</h2>", Path("a.md"))
            self.assertEqual(result, '<h2 id="a">A</h2>' if changed else None, uri)


if __name__ == "__main__":
    unittest.main()
