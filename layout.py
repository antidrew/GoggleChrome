import tkinter.font
from constants import WIDTH, HSTEP, VSTEP
from text import Text


class Layout:
    FONTS = {}
    SIZES = {"h1": 12, "h2": 8, "h3": 4, "big": 4, "small": -2}
    BOLD = ["b", "strong", "h1", "h2", "h3"]
    ITALIC = ["i", "em"]
    OWN_LINE = ["p", "h1", "h2", "h3", "ul", "ol", "li", "div", "br"]
    GAP_AFTER = ["p", "h1", "h2", "h3", "ul", "ol"]
    HIDDEN = ["head", "svg"]

    def __init__(self, nodes):
        self.display_list = []
        self.line = []
        self.cursor_x, self.cursor_y = HSTEP, VSTEP
        self.recurse(nodes)
        self.flush()

    def recurse(self, node, size=12, weight="normal", slant="roman", link=None):
        if isinstance(node, Text):
            for word in node.text.split():
                self.word(word, self.get_font(size, weight, slant, bool(link)), link)
            return
        tag = node.tag
        if tag in self.HIDDEN:
            return
        size += self.SIZES.get(tag, 0)
        if tag in self.BOLD:
            weight = "bold"
        if tag in self.ITALIC:
            slant = "italic"
        if tag == "a":
            link = node.attributes.get("href")
        if tag in self.OWN_LINE:
            self.flush()
        if tag == "li":
            self.word("•", self.get_font(size, weight, slant, False), None)
        for child in node.children:
            self.recurse(child, size, weight, slant, link)
        if tag in self.OWN_LINE:
            self.flush()
        if tag in self.GAP_AFTER:
            self.cursor_y += VSTEP

    def word(self, word, font, link):
        width = font.measure(word)
        if self.cursor_x + width > WIDTH - HSTEP:
            self.flush()
        self.line.append((self.cursor_x, word, font, link))
        self.cursor_x += width + font.measure(" ")

    def flush(self):
        if not self.line:
            return
        ascent = max(font.metrics("ascent") for _, _, font, _ in self.line)
        descent = max(font.metrics("descent") for _, _, font, _ in self.line)
        baseline = self.cursor_y + 1.25 * ascent
        for x, word, font, link in self.line:
            self.display_list.append((x, baseline - font.metrics("ascent"), word, font, link))
        self.cursor_x, self.cursor_y = HSTEP, baseline + 1.25 * descent
        self.line = []

    def get_font(self, size, weight, slant, underline):
        key = (size, weight, slant, underline)
        if key not in self.FONTS:
            self.FONTS[key] = tkinter.font.Font(size=size, weight=weight, slant=slant, underline=underline)
        return self.FONTS[key]
