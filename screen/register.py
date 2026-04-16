from tkinter import *
from tkinter import messagebox
from database.db import get_db


def register_screen(root, go_login):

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
            "Create an account to start managing\n"
            "products, materials, production,\n"
            "workers, and sales easily."
        ),
        bg="#0f172a",
        fg="#94a3b8",
        font=("Segoe UI", 10),
        justify=LEFT
    ).pack(pady=25)

    # ================= RIGHT REGISTER PANEL =================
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
        text="Create Account",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(pady=(0, 5))

    Label(
        card,
        text="Sign up to get started",
        font=("Segoe UI", 11),
        bg="white",
        fg="#64748b"
    ).pack(pady=(0, 20))

    # ================= INPUTS =================
    username_var = StringVar()
    password_var = StringVar()
    confirm_var = StringVar()

    Label(card, text="Username", bg="white").pack(anchor="w")
    ubox = Frame(card, bg="#f1f5f9")
    ubox.pack(fill=X, pady=(6, 14))
    Label(ubox, text="👤", bg="#f1f5f9").pack(side=LEFT, padx=8)
    Entry(
        ubox,
        textvariable=username_var,
        bd=0,
        bg="#f1f5f9",
        font=("Segoe UI", 11)
    ).pack(side=LEFT, fill=X, expand=True, pady=8)

    Label(card, text="Password", bg="white").pack(anchor="w")
    pbox = Frame(card, bg="#f1f5f9")
    pbox.pack(fill=X, pady=(6, 14))
    Label(pbox, text="🔒", bg="#f1f5f9").pack(side=LEFT, padx=8)
    Entry(
        pbox,
        textvariable=password_var,
        show="*",
        bd=0,
        bg="#f1f5f9",
        font=("Segoe UI", 11)
    ).pack(side=LEFT, fill=X, expand=True, pady=8)

    Label(card, text="Confirm Password", bg="white").pack(anchor="w")
    cbox = Frame(card, bg="#f1f5f9")
    cbox.pack(fill=X, pady=(6, 18))
    Label(cbox, text="🔒", bg="#f1f5f9").pack(side=LEFT, padx=8)
    Entry(
        cbox,
        textvariable=confirm_var,
        show="*",
        bd=0,
        bg="#f1f5f9",
        font=("Segoe UI", 11)
    ).pack(side=LEFT, fill=X, expand=True, pady=8)

    # ================= REGISTER LOGIC =================
    def do_register():
        u = username_var.get().strip()
        p = password_var.get().strip()
        c = confirm_var.get().strip()

        if not u or not p or not c:
            messagebox.showerror("Error", "All fields required")
            return

        if p != c:
            messagebox.showerror("Error", "Passwords do not match")
            return

        con = get_db()
        cur = con.cursor()

        # Ensure users table exists
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )
        """)

        try:
            cur.execute(
                "INSERT INTO users(username, password) VALUES (?, ?)",
                (u, p)
            )
            con.commit()
            messagebox.showinfo("Success", "Account created successfully")
            go_login()
        except Exception:
            messagebox.showerror("Error", "Username already exists")
        finally:
            con.close()

    # ================= BUTTONS =================
    Button(
        card,
        text="Create Account",
        bg="#f97316",
        fg="white",
        bd=0,
        font=("Segoe UI", 11, "bold"),
        padx=20,
        pady=12,
        command=do_register
    ).pack(fill=X, pady=(0, 15))

    Button(
        card,
        text="← Back to Login",
        bg="white",
        fg="#0f172a",
        bd=0,
        font=("Segoe UI", 10, "underline"),
        command=go_login
    ).pack()
