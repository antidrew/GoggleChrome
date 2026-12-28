import html
import re
from element import Element
from text import Text


class HTMLParser:
    HEAD_TAGS = ["base", "link", "meta", "title", "noscript"]
    SELF_CLOSING_TAGS = [
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "source", "track", "wbr",
    ]
    # not part of the page: comments, scripts and styles
    SKIP = r"(?is)<!--.*?-->|<(script|style)\b.*?</\1\s*>"

    def __init__(self, body):
        self.body = re.sub(self.SKIP, "", body)
        self.unfinished = []

    def parse(self):
        text = ""
        for c in self.body:
            if c == "<":
                self.add_text(text)
                text = ""
            elif c == ">":
                self.add_tag(text)
                text = ""
            else:
                text += c
        self.add_text(text)
        self.implicit_tags(None)
        while len(self.unfinished) > 1:
            self.close()
        return self.unfinished[0]

    def add_text(self, text):
        if text.strip():
            self.implicit_tags(None)
            parent = self.unfinished[-1]
            parent.children.append(Text(html.unescape(text), parent))

    def add_tag(self, text):
        tag, attributes = self.get_attributes(text)
        if tag.startswith("!"):
            return
        self.implicit_tags(tag)
        open_tags = [node.tag for node in self.unfinished]
        if tag.startswith("/"):
            if tag[1:] in open_tags[1:]:
                while self.unfinished[-1].tag != tag[1:]:
                    self.close()
                self.close()
            return
        if tag in ["p", "li"] and open_tags[-1] == tag:
            self.close()
        parent = self.unfinished[-1] if self.unfinished else None
        self.unfinished.append(Element(tag, attributes, parent))
        if parent and (tag in self.SELF_CLOSING_TAGS or text.endswith("/")):
            self.close()

    def close(self):
        node = self.unfinished.pop()
        self.unfinished[-1].children.append(node)

    def implicit_tags(self, tag):
        while True:
            open_tags = [node.tag for node in self.unfinished]
            if open_tags == [] and tag != "html":
                self.add_tag("html")
            elif open_tags == ["html"] and tag not in ["head", "body", "/html"]:
                self.add_tag("head" if tag in self.HEAD_TAGS else "body")
            elif open_tags == ["html", "head"] and tag not in ["/head"] + self.HEAD_TAGS:
                self.add_tag("/head")
            else:
                break

    def get_attributes(self, text):
        parts = text.rstrip("/").split() or ["!"]
        attributes = {}
        for part in parts[1:]:
            name, _, value = part.partition("=")
            attributes[name.lower()] = html.unescape(value.strip("'\""))
        return parts[0].lower(), attributes
