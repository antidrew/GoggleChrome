import sys
import tkinter
from browser import Browser


if __name__ == "__main__":
    Browser().load(sys.argv[1] if len(sys.argv) > 1 else "https://anydrew.com/projects/goggle-chrome/web/")
    tkinter.mainloop()
