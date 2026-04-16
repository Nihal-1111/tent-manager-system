from tkinter import *
from tkinter import ttk
from database.db import get_db

def raw_material_purchase_history(root, go_back):
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ================= TOP BAR =================
    top = Frame(root, bg="white", height=60)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top,
        text="Raw Material Purchase History",
        bg="white",
        font=("Segoe UI", 18, "bold")
    ).pack(side=LEFT, padx=20)

    Button(
        top,
        text="⬅ Back",
        bg="#ff7a00",
        fg="white",
        font=("Segoe UI", 11, "bold"),
        bd=0,
        padx=16,
        pady=6,
        command=go_back
    ).pack(side=RIGHT, padx=20)

    # ================= TABLE =================
    frame = Frame(root, bg="white")
    frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

    cols = (
        "date",
        "supplier",
        "material",
        "net_mtr",
        "net_qty",
        "rate",
        "gst",
        "amount"
    )

    table = ttk.Treeview(frame, columns=cols, show="headings")

    table.heading("date", text="DATE")
    table.heading("supplier", text="SUPPLIER")
    table.heading("material", text="MATERIAL")
    table.heading("net_mtr", text="NET MTR")
    table.heading("net_qty", text="NET QTY")
    table.heading("rate", text="RATE")
    table.heading("gst", text="GST %")
    table.heading("amount", text="AMOUNT")

    for c in cols:
        table.column(c, width=120, anchor=CENTER)

    table.pack(fill=BOTH, expand=True)

    # ================= LOAD DATA =================
    def load_data():
        con = get_db()
        cur = con.cursor()

        table.delete(*table.get_children())

        cur.execute("""
            SELECT
                rmp.purchase_date,
                s.supplier_name,
                rmp.material_name,
                rmp.primary_qty,
                rmp.secondary_qty,
                rmp.net_qty,
                rmp.rate,
                rmp.gst,
                rmp.amount,
                rm.min_qty,
                rm.name
            FROM raw_material_purchases rmp
            LEFT JOIN suppliers s ON s.id = rmp.supplier_id
            LEFT JOIN raw_materials rm ON rm.name = rmp.material_name
            ORDER BY rmp.purchase_date DESC, rmp.id DESC
        """)

        for r in cur.fetchall():
            # Decide net_mtr and net_qty based on available data
            net_mtr = r["primary_qty"] if r["primary_qty"] else 0
            net_qty = r["secondary_qty"] if r["secondary_qty"] else r["net_qty"]

            table.insert("", END, values=(
                r["purchase_date"],
                r["supplier_name"] or "—",
                r["material_name"],
                round(float(net_mtr), 3),
                round(float(net_qty), 3),
                round(float(r["rate"]), 2),
                round(float(r["gst"]), 2),
                round(float(r["amount"]), 2),
            ))

        con.close()

    load_data()
