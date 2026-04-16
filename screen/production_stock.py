from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

def production_stock_screen(root, go_back=None):

    # ---------- CLEAR ----------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ================= HEADER =================
    header = Frame(root, bg="white", height=70)
    header.pack(fill=X)
    header.pack_propagate(False)

    Label(header, text="Production Stock", font=("Segoe UI", 20, "bold"), bg="white").pack(side=LEFT, padx=20)

    if go_back:
        Button(header, text="⬅ Back", bg="#0f172a", fg="white", bd=0, padx=15, pady=6, command=go_back).pack(side=RIGHT, padx=20)

    # ================= SEARCH BAR =================
    search_frame = Frame(root, bg="#f8fafc")
    search_frame.pack(fill=X, padx=25, pady=10)

    Label(search_frame, text="Search:", bg="#f8fafc").pack(side=LEFT)
    search_var = StringVar()
    search_entry = Entry(search_frame, textvariable=search_var, width=30)
    search_entry.pack(side=LEFT, padx=10)

    # ================= TABLE =================
    cols = ("id", "model_name", "quantity", "created_by", "created_at", "action")
    table = ttk.Treeview(root, columns=cols, show="headings", height=15)
    table.pack(fill=BOTH, expand=True, padx=25, pady=10)

    for c in cols[:-1]:
        table.heading(c, text=c.replace("_", " ").upper())
        table.column(c, anchor=CENTER, width=150)
    table.heading("action", text="ACTION")
    table.column("action", width=100, anchor=CENTER)

    # ================= LOAD DATA =================
    def load_data():
        q = search_var.get().strip()
        table.delete(*table.get_children())
        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT * FROM production_stock
            WHERE model_name LIKE ?
            ORDER BY id DESC
        """, (f"%{q}%",))
        rows = cur.fetchall()
        con.close()

        for r in rows:
            table.insert("", END, values=(r["id"], r["model_name"], r["quantity"], r["created_by"], r["created_at"], "Open"))

    load_data()

    # ================= SEARCH EVENT =================
    def on_search(e=None):
        load_data()
    search_entry.bind("<KeyRelease>", on_search)

    # ================= OPEN DETAILS =================
    def open_details():
        selected = table.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a row first")
            return
        row = table.item(selected)["values"]
        pid = row[0]

        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT * FROM production_materials WHERE production_id=?
        """, (pid,))
        materials = cur.fetchall()
        con.close()

        # details window
        win = Toplevel(root)
        win.title(f"Production Details - {row[1]}")
        win.geometry("500x400")

        Label(win, text=f"Model: {row[1]}", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=5)
        Label(win, text=f"Quantity: {row[2]}", font=("Segoe UI", 12)).pack(anchor="w", padx=20)
        Label(win, text=f"Created By: {row[3]}", font=("Segoe UI", 12)).pack(anchor="w", padx=20)
        Label(win, text=f"Created At: {row[4]}", font=("Segoe UI", 12)).pack(anchor="w", padx=20, pady=(0,10))

        mat_table = ttk.Treeview(win, columns=("material", "used_qty"), show="headings", height=10)
        mat_table.pack(fill=BOTH, expand=True, padx=20, pady=10)
        mat_table.heading("material", text="Material")
        mat_table.heading("used_qty", text="Used Quantity")
        mat_table.column("material", width=250, anchor=CENTER)
        mat_table.column("used_qty", width=150, anchor=CENTER)

        for m in materials:
            mat_table.insert("", END, values=(m["material_name"], m["used_qty"]))

    # ================= DOUBLE CLICK =================
    def on_double_click(e):
        selected = table.identify_row(e.y)
        if selected:
            table.selection_set(selected)
            open_details()

    table.bind("<Double-1>", on_double_click)
