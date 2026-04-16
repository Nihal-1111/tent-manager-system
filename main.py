from tkinter import Tk, PhotoImage
import os

from database.db import init_db
from screen.dashboard import dashboard_screen


def main():
    root = Tk()
    root.geometry("1400x750")
    root.title("Tent Manager")

    # ===== APP LOGO / ICON =====
    icon_path = os.path.join("assets", "logo.png")
    if os.path.exists(icon_path):
        root.iconphoto(False, PhotoImage(file=icon_path))

    init_db()

    dashboard_screen(root)

    root.mainloop()


if __name__ == "__main__":
    main()
