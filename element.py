class Element:
    def __init__(self, tag, attributes, parent):
        self.tag = tag
        self.attributes = attributes
        self.children = []
        self.parent = parent

    def __str__(self):
        return "<" + self.tag + ">"


def find(node, tag):
    if getattr(node, "tag", None) == tag:
        return node
    for child in node.children:
        if found := find(child, tag):
            return found
