from tkinter import *
from tkinter import ttk
from database.db import get_db
from screen.readymade_add_form import readymade_add_form


def readymade_stock_screen(root, go_back=None):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ===== HEADER =====
    header = Frame(root, bg="white", height=70)
    header.pack(fill=X)

    Label(
        header, text="Readymade Stock",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=20)

    Button(
        header, text="➕ Add Readymade",
        bg="#16a34a", fg="white", bd=0, padx=18,
        command=lambda: readymade_add_form(
            root,
            go_back=lambda: readymade_stock_screen(root, go_back)
        )
    ).pack(side=RIGHT, padx=10)

    if go_back:
        Button(
            header, text="⬅ Back",
            bg="#0f172a", fg="white", bd=0, padx=15,
            command=go_back
        ).pack(side=RIGHT, padx=10)

    # ===== TABLE =====
    cols = ("id", "model_no", "model_name", "qty")
    table = ttk.Treeview(root, columns=cols, show="headings", height=16)
    table.pack(fill=BOTH, expand=True, padx=25, pady=20)

    table.heading("model_no", text="MODEL NO")
    table.heading("model_name", text="MODEL NAME")
    table.heading("qty", text="STOCK")

    table.column("id", width=0, stretch=False)
    table.column("model_no", anchor=CENTER, width=160)
    table.column("model_name", anchor=W, width=320)
    table.column("qty", anchor=CENTER, width=120)

    # ===== LOAD =====
    def load():
        table.delete(*table.get_children())
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                rs.id,
                m.model_no,
                m.model_name,
                rs.quantity
            FROM readymade_stock rs
            JOIN models m ON rs.model_id = m.id
            ORDER BY rs.id DESC
        """)

        for r in cur.fetchall():
            table.insert("", END, values=(
                r["id"],
                r["model_no"],
                r["model_name"],
                r["quantity"]
            ))

        con.close()

    load()

    # ===== OPEN DETAILS =====
    def open_details():
        row = table.focus()
        if not row:
            return

        stock_id = table.item(row)["values"][0]

        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT 
                rs.*,
                m.model_no,
                m.model_name
            FROM readymade_stock rs
            JOIN models m ON rs.model_id = m.id
            WHERE rs.id=?
        """, (stock_id,))
        r = cur.fetchone()
        con.close()

        win = Toplevel(root)
        win.title("Readymade Stock Details")
        win.geometry("450x400")

        for k in r.keys():
            Label(
                win,
                text=f"{k.replace('_',' ').title()} : {r[k]}",
                anchor="w"
            ).pack(fill=X, padx=20, pady=4)

    table.bind("<Double-1>", lambda e: open_details())
