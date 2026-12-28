import tkinter
from constants import WIDTH, HEIGHT, SCROLL_STEP
from element import find
from htmlparser import HTMLParser
from layout import Layout
from url import URL


class Browser:
    def __init__(self):
        self.window = tkinter.Tk()
        self.history = []

        bar = tkinter.Frame(self.window)
        bar.pack(fill="x")
        tkinter.Button(bar, text="Back", command=self.back).pack(side="left")
        self.address = tkinter.Entry(bar)
        self.address.pack(side="left", fill="x", expand=True)
        self.canvas = tkinter.Canvas(self.window, width=WIDTH, height=HEIGHT, bg="white")
        self.canvas.pack()

        self.address.bind("<Return>", lambda e: self.load(self.address.get()))
        self.canvas.bind("<Button-1>", self.click)
        self.window.bind("<Down>", lambda e: self.scroll_by(SCROLL_STEP))
        self.window.bind("<Up>", lambda e: self.scroll_by(-SCROLL_STEP))
        self.window.bind("<MouseWheel>", lambda e: self.scroll_by(-SCROLL_STEP if e.delta > 0 else SCROLL_STEP))

    def load(self, address):
        try:
            self.url, body = URL(address).request()
            address = str(self.url)
        except Exception as error:
            body = f"<h1>Can't open this page</h1><p>{error}</p>"
        self.history.append(address)
        self.address.delete(0, "end")
        self.address.insert(0, address)

        self.nodes = HTMLParser(body).parse()
        title = find(self.nodes, "title")
        self.window.title(title.children[0].text if title and title.children else address)
        self.layout = Layout(self.nodes)
        self.scroll = 0
        self.draw()

    def back(self):
        if len(self.history) > 1:
            self.history.pop()
            self.load(self.history.pop())

    def click(self, event):
        for x, y, word, font, link in self.layout.display_list:
            inside = x <= event.x < x + font.measure(word) and 0 <= event.y + self.scroll - y < font.metrics("linespace")
            if link and inside:
                return self.load(str(self.url.join(link)))

    def scroll_by(self, amount):
        bottom = max(0, self.layout.cursor_y - HEIGHT)
        self.scroll = max(0, min(bottom, self.scroll + amount))
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        for x, y, word, font, link in self.layout.display_list:
            if self.scroll - font.metrics("linespace") < y < self.scroll + HEIGHT:
                self.canvas.create_text(x, y - self.scroll, text=word, font=font, anchor="nw", fill="blue" if link else "black")
