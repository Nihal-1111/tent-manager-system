from tkinter import *
from tkinter import ttk


BG_APP = "#e5e7eb"
BG_TOP = "#1f2933"
BG_CARD = "white"
BG_SECTION = "#f3f4f6"


def clear_root(root):
    for w in root.winfo_children():
        w.destroy()


def top_bar(root, title, back_cmd=None):
    top = Frame(root, bg=BG_TOP, height=55)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(top, text=title,
          bg=BG_TOP, fg="white",
          font=("Segoe UI", 16, "bold")).pack(side=LEFT, padx=15)

    if back_cmd:
        Button(top, text="◀ BACK",
               bg="#374151", fg="white",
               font=("Segoe UI",10,"bold"),
               bd=0, padx=20, pady=6,
               command=back_cmd).pack(side=RIGHT, padx=15)

    return top


def page_container(root):
    root.configure(bg=BG_APP)
    main = Frame(root, bg=BG_APP)
    main.pack(fill=BOTH, expand=True, padx=10, pady=10)
    return main


def card(parent, title=None):
    f = Frame(parent, bg=BG_CARD, relief=RIDGE, bd=2)
    if title:
        Label(f, text=title,
              bg=BG_SECTION,
              font=("Segoe UI", 11, "bold"),
              anchor="w").pack(fill=X)
    return f


def section(parent, title):
    f = Frame(parent, bg=BG_CARD, relief=RIDGE, bd=2)
    Label(f, text=title,
          bg=BG_SECTION,
          font=("Segoe UI", 11, "bold"),
          anchor="w").pack(fill=X)
    return f