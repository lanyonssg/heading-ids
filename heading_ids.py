"""Lanyon plugin: give every h1 to h6 an id made from its text, in kebab case.

It runs twice on a page. The first time is on the page's own content, before
its layout, so that other plugins can use the ids there. The second is on the
finished page, for headings that come from layouts and includes.
See README.md for the exact rule.
"""
import re
from html.parser import HTMLParser
from pathlib import PurePosixPath

from lanyon.builtin.text_case import kebab_case

HTML_TYPES = (".html", ".htm", ".xhtml", ".php")
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}

# Text that can look like it has headings in it. Adding an id to one in a PHP
# or JavaScript string could break the code.
_NOT_HTML = re.compile(
    r"<!--.*?-->|<\?.*?(?:\?>|\Z)|<(script|style|textarea|title)\b.*?</\1\s*>",
    re.DOTALL | re.IGNORECASE,
)


def register(lanyon):
    for extension in HTML_TYPES:
        lanyon.file_type(extension, lambda content, page, site: add_ids(content))


def after_render(site, page, rendered, path):
    # Where the page is written, as `path` can be Markdown.
    return add_ids(rendered) if _is_html(str(page.get("uri", path))) else None


def _is_html(uri):
    """Whether Lanyon writes a page with this uri as HTML. "/docs/" and "/about" are HTML too."""
    suffix = PurePosixPath(uri).suffix.lower()
    # In "/v1.2/" and "/v1.2", the ".2" isn't an extension.
    return uri.endswith("/") or not re.fullmatch(r"\.[a-z]\w*", suffix) or suffix in HTML_TYPES


def add_ids(html):
    parser = _Headings(html)
    used = parser.ids
    result, position = [], 0
    for start, text in parser.without_id:
        base = kebab_case("".join(text)) or "section"
        slug, n = base, 0
        while slug in used:
            n += 1
            slug = f"{base}-{n}"
        used.add(slug)
        after_name = start + len("<h1")
        result += [html[position:after_name], f' id="{slug}"']
        position = after_name
    return "".join(result) + html[position:]


class _Headings(HTMLParser):
    """Finds the headings without an id, and every id that is already used."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.without_id = []  # (position in html, [text, ...])
        self._text = None  # the text of the heading being read
        # Blanked out rather than removed, so that positions stay the same.
        html = _NOT_HTML.sub(lambda match: " " * len(match[0]), html)
        self._lines = [0] + [match.end() for match in re.finditer("\n", html)]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        existing = next((value for name, value in attrs if name == "id" and value), None)
        if existing:
            self.ids.add(existing)
        if tag in HEADINGS:
            self._text = []
            if not existing:
                line, column = self.getpos()
                self.without_id.append((self._lines[line - 1] + column, self._text))
        elif tag == "br":
            self.handle_data(" ")

    def handle_endtag(self, tag):
        if tag in HEADINGS:
            self._text = None

    def handle_data(self, data):
        if self._text is not None:
            self._text.append(data)
