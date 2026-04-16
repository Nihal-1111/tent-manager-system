from tkinter import *
from tkinter import messagebox
from database.db import get_db
from screen.register import register_screen


def login_screen(root, open_dashboard):

    # ---------- CLEAR ----------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")
    root.geometry("1100x650")

    # ================= LEFT BRAND PANEL =================
    left = Frame(root, bg="#0f172a", width=520)
    left.pack(side=LEFT, fill=Y)
    left.pack_propagate(False)

    Label(
        left,
        text="⛺",
        font=("Segoe UI", 42),
        bg="#0f172a",
        fg="#fb923c"
    ).pack(pady=(140, 10))

    Label(
        left,
        text="TentWorkshop",
        font=("Segoe UI", 26, "bold"),
        bg="#0f172a",
        fg="white"
    ).pack()

    Label(
        left,
        text="Production Management System",
        font=("Segoe UI", 12),
        bg="#0f172a",
        fg="#cbd5f5"
    ).pack(pady=6)

    Label(
        left,
        text=(
            "Manage your tent workshop efficiently.\n"
            "Track products, materials, production,\n"
            "workers, and sales all in one place."
        ),
        bg="#0f172a",
        fg="#94a3b8",
        font=("Segoe UI", 10),
        justify=LEFT
    ).pack(pady=25)

    # ================= RIGHT LOGIN PANEL =================
    right = Frame(root, bg="#f8fafc")
    right.pack(side=RIGHT, expand=True, fill=BOTH)

    card = Frame(
        right,
        bg="white",
        padx=40,
        pady=35,
        highlightbackground="#e5e7eb",
        highlightthickness=1
    )
    card.place(relx=0.5, rely=0.5, anchor="center")

    Label(
        card,
        text="Welcome Back",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(pady=(0, 5))

    Label(
        card,
        text="Sign in to your account",
        font=("Segoe UI", 11),
        bg="white",
        fg="#64748b"
    ).pack(pady=(0, 20))

    # ================= INPUTS =================
    user_var = StringVar()
    pass_var = StringVar()

    Label(card, text="Username", bg="white").pack(anchor="w")
    user_box = Frame(card, bg="#f1f5f9")
    user_box.pack(fill=X, pady=(6, 14))
    Label(user_box, text="👤", bg="#f1f5f9").pack(side=LEFT, padx=8)
    Entry(
        user_box,
        textvariable=user_var,
        bd=0,
        bg="#f1f5f9",
        font=("Segoe UI", 11)
    ).pack(side=LEFT, fill=X, expand=True, pady=8)

    Label(card, text="Password", bg="white").pack(anchor="w")
    pass_box = Frame(card, bg="#f1f5f9")
    pass_box.pack(fill=X, pady=(6, 18))
    Label(pass_box, text="🔒", bg="#f1f5f9").pack(side=LEFT, padx=8)
    Entry(
        pass_box,
        textvariable=pass_var,
        show="*",
        bd=0,
        bg="#f1f5f9",
        font=("Segoe UI", 11)
    ).pack(side=LEFT, fill=X, expand=True, pady=8)

    # ================= LOGIN LOGIC =================
    def do_login():
        u = user_var.get().strip()
        p = pass_var.get().strip()

        if not u or not p:
            messagebox.showerror("Error", "Enter username & password")
            return

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (u, p)
        )
        ok = cur.fetchone()
        con.close()

        if ok:
            open_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials")

    Button(
        card,
        text="Sign In",
        bg="#f97316",
        fg="white",
        bd=0,
        font=("Segoe UI", 11, "bold"),
        padx=20,
        pady=12,
        command=do_login
    ).pack(fill=X, pady=(0, 15))

    Button(
        card,
        text="Create new account",
        bg="white",
        fg="#0f172a",
        bd=0,
        font=("Segoe UI", 10, "underline"),
        command=lambda: register_screen(
            root,
            lambda: login_screen(root, open_dashboard)
        )
    ).pack()
