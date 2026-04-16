from tkinter import *
from tkinter import ttk
from database.db import get_db


def supplier_material_report_screen(root, go_back):

    # -------- CLEAR --------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # -------- TOP BAR --------
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top,
        text="Supplier-wise Raw Material Report",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        top,
        text="⬅ Back",
        command=go_back,
        bg="#e5e7eb",
        bd=0,
        padx=20,
        pady=8
    ).pack(side=RIGHT, padx=25)

    # -------- FILTER --------
    filter_frame = Frame(root, bg="#f8fafc")
    filter_frame.pack(fill=X, padx=25, pady=10)

    Label(filter_frame, text="Supplier").pack(side=LEFT)

    supplier_cb = ttk.Combobox(filter_frame, width=30)
    supplier_cb.pack(side=LEFT, padx=10)

    def load_suppliers():
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT name FROM suppliers ORDER BY name")
        supplier_cb["values"] = [r[0] for r in cur.fetchall()]
        con.close()

    load_suppliers()

    # -------- TABLE --------
    frame = Frame(root, bg="#f8fafc")
    frame.pack(fill=BOTH, expand=True, padx=25, pady=10)

    cols = (
        "date", "bill",
        "material", "quality", "hsn",
        "primary_qty", "primary_unit",
        "secondary_qty", "secondary_unit",
        "rate", "amount"
    )

    table = ttk.Treeview(frame, columns=cols, show="headings", height=15)

    headings = [
        "DATE", "BILL NO",
        "MATERIAL", "QUALITY", "HSN",
        "PRIMARY QTY", "UNIT",
        "SECONDARY QTY", "UNIT",
        "RATE", "AMOUNT"
    ]

    for c, h in zip(cols, headings):
        table.heading(c, text=h)
        table.column(c, anchor="center")

    table.pack(fill=BOTH, expand=True)

    # -------- LOAD DATA --------
    def load_data():
        table.delete(*table.get_children())

        if not supplier_cb.get():
            return

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT
                p.purchase_date,
                p.bill_no,
                m.name,
                p.quality,
                p.hsn,
                p.primary_qty,
                p.primary_unit,
                p.secondary_qty,
                p.secondary_unit,
                p.rate,
                p.amount
            FROM raw_material_purchases p
            JOIN suppliers s ON p.supplier_id = s.id
            JOIN raw_materials m ON p.material_id = m.id
            WHERE s.name = ?
            ORDER BY p.purchase_date DESC
        """, (supplier_cb.get(),))

        for r in cur.fetchall():
            table.insert("", END, values=r)

        con.close()

    Button(
        filter_frame,
        text="Load Report",
        command=load_data,
        bg="#2563eb",
        fg="white",
        padx=15
    ).pack(side=LEFT)

