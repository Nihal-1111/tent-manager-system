from tkinter import *
from tkinter import ttk
from database.db import get_db


def sales_profit_screen(root, go_dashboard=None):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ===== HEADER =====
    header = Frame(root, bg="white", height=70)
    header.pack(fill=X)

    Label(
        header, text="Sales & Profit",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=20)

    if go_dashboard:
        Button(
            header, text="⬅ Dashboard",
            bg="#0f172a", fg="white", bd=0, padx=15,
            command=go_dashboard
        ).pack(side=RIGHT, padx=10)

    # ===== TABLE =====
    cols = ("date", "customer", "model_no", "model_name", "qty", "rate", "total")
    table = ttk.Treeview(root, columns=cols, show="headings", height=16)
    table.pack(fill=BOTH, expand=True, padx=25, pady=20)

    headings = {
        "date": "DATE",
        "customer": "CUSTOMER",
        "model_no": "MODEL NO",
        "model_name": "MODEL NAME",
        "qty": "QTY",
        "rate": "RATE",
        "total": "TOTAL"
    }

    for c in cols:
        table.heading(c, text=headings[c])
        table.column(c, anchor=CENTER, width=140)

    table.column("model_name", width=260)

    # ===== LOAD SALES =====
    def load_sales():
        table.delete(*table.get_children())

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                s.sale_date,
                s.customer_name,
                m.model_no,
                m.model_name,
                s.quantity,
                s.rate,
                s.total
            FROM sales s
            JOIN models m ON s.model_id = m.id
            ORDER BY s.id DESC
        """)

        for r in cur.fetchall():
            table.insert("", END, values=(
                r["sale_date"],
                r["customer_name"],
                r["model_no"],
                r["model_name"],
                r["quantity"],
                r["rate"],
                r["total"]
            ))

        con.close()

    load_sales()

    # ===== SUMMARY =====
    footer = Frame(root, bg="white")
    footer.pack(fill=X, padx=20, pady=10)

    def load_summary():
        con = get_db()
        cur = con.cursor()

        cur.execute("SELECT SUM(total) as total_sales FROM sales")
        total_sales = cur.fetchone()["total_sales"] or 0

        Label(
            footer,
            text=f"TOTAL SALES : ₹ {total_sales}",
            font=("Segoe UI", 14, "bold"),
            bg="white", fg="#16a34a"
        ).pack(side=LEFT, padx=10)

        con.close()

    load_summary()
