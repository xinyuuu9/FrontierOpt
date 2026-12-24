"""Visible text and math alttext from version-pinned HTML, for three legacy inputs."""

from html.parser import HTMLParser
import hashlib
import re


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = None
        self.math_count = 0
        self.blocks = {"p", "li", "br", "div", "h2", "figcaption"}

    def handle_starttag(self, tag, attrs):
        if self.skip:
            return
        d = dict(attrs)
        if tag in ("style", "script", "math"):
            self.skip = tag
            if tag == "math":
                self.parts.append(" $" + d["alttext"] + "$ ")
                self.math_count += 1
        elif tag == "img":
            self.parts.append(" [image: " + d.get("alt", "") + "] ")
        elif tag in self.blocks:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip:
                self.skip = None
        elif tag in self.blocks:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def visible(b):
    parser = VisibleText()
    parser.feed(b.decode())
    parser.close()
    s = re.sub(r"[ \t]+", " ", "".join(parser.parts))
    s = re.sub(r"\n *\n", "\n\n", s)
    return parser.math_count, "\n" + re.sub(r"\n{3,}", "\n\n", s)


def legacy_html(a, b):
    count, s = visible(b)
    header = (
        f"Original HTML: {a['html_name']}\nOriginal SHA256: {hashlib.sha256(b).hexdigest()}\n"
        f"All {count} original math alttext strings retained verbatim. Visible text extraction only.\n"
    )
    # Whitespace differences between HTML page template revisions. No content edits.
    for start, end, space in reversed(a["whitespace"]):
        if s[start:end].strip() or space.strip():
            raise ValueError("Non-space change")
        s = s[:start] + space + s[end:]
    return (header + s).encode()
