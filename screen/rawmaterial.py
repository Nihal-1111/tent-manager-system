from tkinter import *
from tkinter import ttk
from database.db import get_db
from screen.raw_material_form import raw_material_form
from screen.add_supplier_form import add_supplier_form

# ================= THEME =================
def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="white",
        foreground="#0f172a",
        rowheight=34,
        fieldbackground="white",
        font=("Segoe UI", 10)
    )
    style.configure(
        "Treeview.Heading",
        background="#f1f5f9",
        foreground="#0f172a",
        font=("Segoe UI", 10, "bold")
    )
    style.map(
        "Treeview",
        background=[("selected", "#ff7a00")],
        foreground=[("selected", "white")]
    )

# ================= MAIN SCREEN =================
def rawmaterial_screen(root, go_dashboard):

    # clear screen
    for w in root.winfo_children():
        w.destroy()

    apply_theme(root)
    root.configure(bg="#f8fafc")

    view_mode = StringVar(value="PURCHASE")
    supplier_var = StringVar(value="All")
    search_var = StringVar()

    # ================= TOP BAR =================
    top = Frame(root, bg="white", height=60)
    top.pack(fill=X)
    top.pack_propagate(False)

    title_label = Label(
        top,
        text="Purchase History",
        bg="white",
        fg="#0f172a",
        font=("Segoe UI", 18, "bold")
    )
    title_label.pack(side=LEFT, padx=20)

    Button(
        top,
        text="⬅ Dashboard",
        bg="#ff7a00",
        fg="white",
        font=("Segoe UI", 11, "bold"),
        bd=0,
        padx=16,
        pady=6,
        command=go_dashboard
    ).pack(side=RIGHT, padx=20)

    # ================= FILTER BAR =================
    bar = Frame(root, bg="#f8fafc")
    bar.pack(fill=X, pady=(10, 0), padx=20)

    Button(
        bar,
        text="📜 Purchase History",
        bg="#ff7a00",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=14,
        pady=6,
        command=lambda: switch_view("PURCHASE")
    ).pack(side=LEFT)

    Button(
        bar,
        text="🏢 Suppliers",
        bg="#e5e7eb",
        fg="#111827",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=14,
        pady=6,
        command=lambda: switch_view("SUPPLIERS")
    ).pack(side=LEFT, padx=8)

    Label(bar, text="Supplier:", bg="#f8fafc").pack(side=LEFT, padx=(20, 5))
    supplier_cb = ttk.Combobox(
        bar,
        textvariable=supplier_var,
        state="readonly",
        width=20
    )
    supplier_cb.pack(side=LEFT, padx=(0, 15))

    Label(bar, text="Search:", bg="#f8fafc").pack(side=LEFT)
    Entry(bar, textvariable=search_var, width=25).pack(side=LEFT, padx=(5, 15))

    Button(
        bar,
        text="+ Add Supplier",
        bg="#e5e7eb",
        fg="#111827",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=14,
        pady=6,
        command=lambda: add_supplier_form(
            root,
            go_back=lambda: rawmaterial_screen(root, go_dashboard)
        )
    ).pack(side=RIGHT)

    Button(
        bar,
        text="+ Add / Purchase",
        bg="#ff7a00",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=16,
        pady=6,
        command=lambda: raw_material_form(
            root,
            go_back=lambda: rawmaterial_screen(root, go_dashboard)
        )
    ).pack(side=RIGHT, padx=10)

    # ================= TABLE =================
    table_frame = Frame(root, bg="white")
    table_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

    table = None

    # ================= FUNCTIONS =================
    def switch_view(mode):
        view_mode.set(mode)
        supplier_var.set("All")
        search_var.set("")
        supplier_cb.config(state="readonly" if mode == "PURCHASE" else "disabled")
        title_label.config(
            text="Purchase History" if mode == "PURCHASE" else "Supplier List"
        )
        build_table()

    def load_suppliers():
        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT supplier_name FROM suppliers ORDER BY supplier_name"
        )
        supplier_cb["values"] = ["All"] + [
            r["supplier_name"] for r in cur.fetchall()
        ]
        con.close()

    def load_data(*args):
        nonlocal table
        if not table:
            return

        q = search_var.get().lower()
        table.delete(*table.get_children())

        con = get_db()
        cur = con.cursor()

        if view_mode.get() == "PURCHASE":
            cur.execute("""
                SELECT rmp.purchase_date,
                       s.supplier_name,
                       rmp.material_name,
                       rmp.primary_qty,
                       rmp.secondary_qty,
                       rmp.net_qty,
                       rmp.rate,
                       rmp.gst,
                       rmp.amount
                FROM raw_material_purchases rmp
                LEFT JOIN suppliers s ON s.id = rmp.supplier_id
                ORDER BY rmp.purchase_date DESC, rmp.id DESC
            """)

            for r in cur.fetchall():
                if supplier_var.get() != "All" and r["supplier_name"] != supplier_var.get():
                    continue

                if q and q not in (r["material_name"] or "").lower() \
                   and q not in (r["supplier_name"] or "").lower():
                    continue

                table.insert("", END, values=(
                    r["purchase_date"],
                    r["supplier_name"] or "—",
                    r["material_name"],
                    round(float(r["primary_qty"] or 0), 3),
                    round(float(r["secondary_qty"] or r["net_qty"] or 0), 3),
                    round(float(r["rate"]), 2),
                    round(float(r["gst"]), 2),
                    round(float(r["amount"]), 2),
                ))
        else:
            cur.execute("""
                SELECT company_name, supplier_name, phone, opening_balance
                FROM suppliers
            """)

            for r in cur.fetchall():
                if q and q not in (r["company_name"] or "").lower() \
                   and q not in (r["supplier_name"] or "").lower():
                    continue

                table.insert("", END, values=(
                    r["company_name"],
                    r["supplier_name"],
                    r["phone"],
                    r["opening_balance"]
                ))

        con.close()

    def build_table():
        nonlocal table
        for w in table_frame.winfo_children():
            w.destroy()

        if view_mode.get() == "PURCHASE":
            cols = (
                "date", "supplier", "material",
                "net_mtr", "net_qty", "rate", "gst", "amount"
            )
        else:
            cols = ("company", "supplier", "phone", "opening")

        table = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings"
        )

        for c in cols:
            table.heading(c, text=c.replace("_", " ").upper())
            table.column(c, width=130, anchor=CENTER)

        table.pack(fill=BOTH, expand=True)

        scroll_x = Scrollbar(
            table_frame,
            orient=HORIZONTAL,
            command=table.xview
        )
        table.configure(xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)

        load_data()

    supplier_cb.bind("<<ComboboxSelected>>", load_data)
    search_var.trace_add("write", load_data)

    load_suppliers()
    build_table()
