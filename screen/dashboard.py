from tkinter import *
from tkinter import ttk
from datetime import date
from database.db import get_db
import sqlite3 

from screen.add_worker import add_worker_screen

from screen.products_models import products_models_screen
from screen.model_form import model_form_screen
from screen.rawmaterial import rawmaterial_screen
from screen.production import production_screen
from screen.stock import stock_screen
from screen.sales_profit import sales_profit_screen
from screen.reports_menu import reports_menu_screen
from screen.worker_payment import worker_payment_screen



def dashboard_screen(root):

    # ---------------- CLEAR SCREEN ----------------
    for w in root.winfo_children():
        w.destroy()

    root.geometry("1400x780")
    root.title("TentWorkshop Management System")
    root.configure(bg="#f3f4f6")

    # ---------------- DATABASE ----------------
    db = get_db()
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    # ---------------- SIDEBAR ----------------
    sidebar = Frame(root, bg="#0f172a", width=240)
    sidebar.pack(side=LEFT, fill=Y)
    sidebar.pack_propagate(False)

    Label(sidebar, text="🏕 TentWorkshop", fg="white", bg="#0f172a",
          font=("Segoe UI", 18, "bold"), pady=25).pack()

    def nav(text, command=None, active=False):
        Button(
            sidebar,
            text=text,
            command=command,
            bg="#f97316" if active else "#0f172a",
            fg="white",
            font=("Segoe UI", 12),
            anchor="w",
            bd=0,
            padx=20,
            pady=12,
            activebackground="#f97316"
        ).pack(fill=X, pady=2)

    # ---------------- NAVIGATION ----------------
    nav("Dashboard", command=lambda: dashboard_screen(root), active=True)

    nav(
    "Products & Models",
    command=lambda: products_models_screen(
        root,
        open_model_form=lambda: model_form_screen(
            root,
            go_back=lambda: products_models_screen(
                root,
                open_model_form=lambda: model_form_screen(
                    root,
                    go_back=lambda: dashboard_screen(root)
                ),
                open_worker_form=lambda: add_worker_screen(
                    root,
                    go_back=lambda: dashboard_screen(root)
                ),
                go_dashboard=lambda: dashboard_screen(root)
            )
        ),
        open_worker_form=lambda: add_worker_screen(
            root,
            go_back=lambda: products_models_screen(
                root,
                open_model_form=lambda: model_form_screen(
                    root,
                    go_back=lambda: dashboard_screen(root)
                ),
                open_worker_form=lambda: add_worker_screen(
                    root,
                    go_back=lambda: dashboard_screen(root)
                ),
                go_dashboard=lambda: dashboard_screen(root)
            )
        ),
        go_dashboard=lambda: dashboard_screen(root)
    )
)

    nav("Raw Materials", command=lambda: rawmaterial_screen(root, go_dashboard=lambda: dashboard_screen(root)))
    nav("Production", command=lambda: production_screen(root, go_dashboard=lambda: dashboard_screen(root)))
    nav("Stock", command=lambda: stock_screen(root, go_dashboard=lambda: dashboard_screen(root)))
    nav("Sales & Profit", command=lambda: sales_profit_screen(root, go_dashboard=lambda: dashboard_screen(root)))
    nav("Worker Payment", command=lambda: worker_payment_screen(root, go_dashboard=lambda: dashboard_screen(root)))
    nav("Reports", command=lambda: reports_menu_screen(root, go_dashboard=lambda: dashboard_screen(root)))

    Label(sidebar, bg="#0f172a").pack(expand=True)
    nav("Logout", command=root.destroy)

    # ---------------- MAIN ----------------
    main = Frame(root, bg="#f3f4f6")
    main.pack(side=LEFT, fill=BOTH, expand=True, padx=25, pady=20)

    # ---------- TOP CARDS ----------
    cards = Frame(main, bg="#f3f4f6")
    cards.pack(fill=X)

    def info_card(parent, title, value, bg="#ffffff"):
        card = Frame(parent, bg=bg, width=260, height=110)
        card.pack(side=LEFT, padx=10)
        card.pack_propagate(False)

        Label(card, text=title, bg=bg, fg="#64748b",
              font=("Segoe UI", 10)).pack(anchor="w", padx=15, pady=(15, 0))
        Label(card, text=value, bg=bg, fg="#0f172a",
              font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=15)

    cur.execute("SELECT COUNT(*) FROM products")
    total_products = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM raw_materials")
    raw_count = cur.fetchone()[0]

    cur.execute("SELECT IFNULL(SUM(quantity),0) FROM production WHERE strftime('%Y-%m', date)=strftime('%Y-%m','now')")
    month_production = cur.fetchone()[0]

    cur.execute("SELECT IFNULL(SUM(total_amount - paid_amount),0) FROM worker_payment WHERE status='pending'")
    pending_pay = cur.fetchone()[0]

    info_card(cards, "Total Products", total_products, "#fff7ed")
    info_card(cards, "Raw Materials", raw_count)
    info_card(cards, "This Month Production", month_production, "#ecfdf5")
    info_card(cards, "Pending Payments", f"₹{pending_pay}", "#fffbeb")

    # ---------- PROFIT / LOSS ----------
    mid = Frame(main, bg="#f3f4f6")
    mid.pack(fill=X, pady=20)

    profit = Frame(mid, bg="white", width=750, height=180)
    profit.pack(side=LEFT, padx=10)
    profit.pack_propagate(False)

    Label(profit, text="Today's Profit / Loss", bg="white",
          font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=10)

    row = Frame(profit, bg="white")
    row.pack(fill=X, padx=20)

    def stat(parent, title, value, color):
        f = Frame(parent, bg="white")
        f.pack(side=LEFT, expand=True)
        Label(f, text=title, bg="white", fg="#64748b").pack(anchor="w")
        Label(f, text=value, bg="white", fg=color,
              font=("Segoe UI", 16, "bold")).pack(anchor="w")

    today = date.today().isoformat()
    cur.execute("SELECT IFNULL(SUM(total),0) FROM sales WHERE sale_date=?", (today,))
    sales_today = cur.fetchone()[0] or 0
    cur.execute("SELECT IFNULL(SUM(amount),0) FROM expenses WHERE date=?", (today,))
    expense_today = cur.fetchone()[0] or 0

    stat(row, "Sales", f"₹{sales_today}", "#16a34a")
    stat(row, "Expenses", f"₹{expense_today}", "#dc2626")
    stat(row, "Net Profit", f"₹{sales_today - expense_today}", "#f97316")

    # ---------- LOW STOCK ----------
    low = Frame(mid, bg="white", width=350, height=180)
    low.pack(side=LEFT, padx=10)
    low.pack_propagate(False)

    Label(low, text="⚠ Low Stock Alert", bg="white", fg="#b45309",
          font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=10)

    cur.execute("""
        SELECT rm.name, IFNULL(rms.primary_qty,0) AS quantity, IFNULL(rm.min_qty,0) AS min_qty
        FROM raw_materials rm
        LEFT JOIN raw_material_stock rms ON rm.id=rms.material_id
        WHERE IFNULL(rms.primary_qty,0) <= IFNULL(rm.min_qty,0)
    """)
    for r in cur.fetchall():
        line = Frame(low, bg="white")
        line.pack(fill=X, padx=15, pady=4)
        Label(line, text=r["name"], bg="white").pack(side=LEFT)
        Label(line, text=f'{r["quantity"]}/{r["min_qty"]}', fg="#dc2626", bg="white").pack(side=RIGHT)

    # ---------- RECENT PRODUCTION ----------
    bottom = Frame(main, bg="#f3f4f6")
    bottom.pack(fill=BOTH, expand=True)

    recent = Frame(bottom, bg="white")
    recent.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
    Label(recent, text="Recent Production", bg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=10)

    tree = ttk.Treeview(recent, columns=("Model No","Model Name","Qty","Date"), show="headings", height=6)
    for col in ("Model No","Model Name","Qty","Date"):
        tree.heading(col, text=col)
        tree.column(col, anchor="center")
    tree.pack(fill=BOTH, padx=15)

    cur.execute("""
        SELECT m.model_no, m.model_name, p.quantity, p.date
        FROM production p
        JOIN models m ON m.id=p.model_id
        ORDER BY p.date DESC
        LIMIT 6
    """)
    for r in cur.fetchall():
        tree.insert("", END, values=(r["model_no"], r["model_name"], r["quantity"], r["date"]))

    # ---------- WORKER PAYMENTS ----------
    workers = Frame(bottom, bg="white", width=350)
    workers.pack(side=LEFT, fill=Y, padx=10)
    workers.pack_propagate(False)
    Label(workers, text="Pending Worker Payments", bg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=10)

    cur.execute("SELECT id, (total_amount - paid_amount) AS pending FROM worker_payment WHERE status='pending' LIMIT 5")
    for r in cur.fetchall():
        card = Frame(workers, bg="#f8fafc")
        card.pack(fill=X, padx=15, pady=6)
        Label(card, text=f"Worker ID #{r['id']}", bg="#f8fafc", font=("Segoe UI",11,"bold")).pack(anchor="w", padx=10)
        Label(card, text=f"₹{r['pending']}", bg="#f8fafc", fg="#dc2626").pack(anchor="e", padx=10, pady=4)

    db.close()
