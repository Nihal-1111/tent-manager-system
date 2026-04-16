from tkinter import *
from tkinter import ttk
from database.db import get_db
from screen.production_stock import production_stock_screen
from screen.readymade_stock import readymade_stock_screen


def stock_screen(root, go_dashboard=None):

    # ================= CLEAR =================
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ================= HEADER =================
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top,
        text="Stock Management",
        font=("Segoe UI", 20, "bold"),
        bg="white",
        fg="#0f172a"
    ).pack(side=LEFT, padx=25)

    if go_dashboard:
        Button(
            top,
            text="🏠 Dashboard",
            bg="#e5e7eb",
            fg="#111827",
            bd=0,
            padx=18,
            pady=8,
            command=go_dashboard
        ).pack(side=RIGHT, padx=25)

    # ================= TABS / BUTTONS =================
    tab_bar = Frame(root, bg="#f1f5f9")
    tab_bar.pack(fill=X)

    # ================= BODY =================
    body = Frame(root, bg="#f8fafc")
    body.pack(fill=BOTH, expand=True, padx=20, pady=15)

    def clear_body():
        for w in body.winfo_children():
            w.destroy()

    # ================= RAW MATERIAL STOCK =================
    def show_raw_stock():
        clear_body()

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT
                rm.name AS material,
                IFNULL(SUM(rms.primary_qty),0) AS net_mtr,
                IFNULL(SUM(rms.secondary_qty),0) AS net_qty
            FROM raw_material_stock rms
            JOIN raw_materials rm ON rm.id = rms.material_id
            GROUP BY rm.name
            ORDER BY rm.name
        """)

        rows = cur.fetchall()
        con.close()

        table = ttk.Treeview(body, columns=("material", "net_mtr", "net_qty"), show="headings")
        table.pack(fill=BOTH, expand=True)

        table.heading("material", text="MATERIAL")
        table.heading("net_mtr", text="NET METER")
        table.heading("net_qty", text="NET QTY")

        table.column("material", width=350, anchor=W)
        table.column("net_mtr", width=150, anchor=CENTER)
        table.column("net_qty", width=150, anchor=CENTER)

        for r in rows:
            table.insert("", END, values=(
                r["material"],
                round(float(r["net_mtr"]), 3),
                round(float(r["net_qty"]), 3)
            ))

    # ================= PRODUCTION STOCK =================
    def show_production_stock():
        production_stock_screen(
            body,
            go_back=lambda: stock_screen(root, go_dashboard)
        )

    # ================= READYMADE STOCK =================
    def show_readymade_stock():
        readymade_stock_screen(
            body,
            go_back=lambda: stock_screen(root, go_dashboard)
        )

    # ================= TAB BUTTONS =================
    Button(tab_bar, text="Raw Material Stock", width=22,
           command=show_raw_stock).pack(side=LEFT, padx=5, pady=6)

    Button(tab_bar, text="Production Stock", width=22,
           command=show_production_stock).pack(side=LEFT, padx=5, pady=6)

    Button(tab_bar, text="Readymade Stock", width=22,
           command=show_readymade_stock).pack(side=LEFT, padx=5, pady=6)

    # ================= DEFAULT =================
    show_raw_stock()
