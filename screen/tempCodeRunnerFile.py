from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

# ================= STOCK DEDUCTION =================
def deduct_stock(model_id, qty, source):
    con = get_db()
    cur = con.cursor()

    table = "production_stock" if source == "PRODUCTION" else "ready_stock"

    # Get available quantity
    cur.execute(f"""
        SELECT quantity FROM {table}
        WHERE model_name = (SELECT model_name FROM models WHERE id=?)
    """, (model_id,))
    row = cur.fetchone()
    available = row["quantity"] if row else 0

    if qty > available:
        con.close()
        return False, available

    # Deduct quantity
    cur.execute(f"""
        UPDATE {table}
        SET quantity = quantity - ?
        WHERE model_name = (SELECT model_name FROM models WHERE id=?)
    """, (qty, model_id))
    con.commit()
    con.close()
    return True, available


# ================= SALES PROFIT SCREEN =================
def sales_profit_screen(root, go_dashboard=None):

    # ---------- CLEAR ----------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ---------- HEADER ----------
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(top, text="Sales & Profit", bg="white",
          font=("Segoe UI", 20, "bold")).pack(side=LEFT, padx=25)

    if go_dashboard:
        Button(top, text="🏠 Dashboard", bg="#e5e7eb", bd=0,
               padx=20, pady=8, command=go_dashboard).pack(side=RIGHT, padx=15)

    # ---------- SUMMARY CARDS ----------
    card_frame = Frame(root, bg="#f8fafc")
    card_frame.pack(fill=X, padx=25, pady=15)

    def card(title, var):
        f = Frame(card_frame, bg="white", width=260, height=110)
        f.pack(side=LEFT, padx=10)
        f.pack_propagate(False)
        Label(f, text=title, bg="white", fg="#64748b").pack(anchor="w", padx=15, pady=(12,0))
        Label(f, textvariable=var, bg="white",
              font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=15)

    total_sales = StringVar(value="₹0.00")
    total_paid = StringVar(value="₹0.00")
    total_pending = StringVar(value="₹0.00")

    card("Total Sales", total_sales)
    card("Paid Amount", total_paid)
    card("Pending Amount", total_pending)

    # ---------- TABLE ----------
    frame = Frame(root, bg="white")
    frame.pack(fill=BOTH, expand=True, padx=25, pady=15)

    cols = ("date","customer","model","source","qty","total","paid","pending")
    table = ttk.Treeview(frame, columns=cols, show="headings", height=12)
    table.pack(fill=BOTH, expand=True)

    for c in cols:
        table.heading(c, text=c.upper())
        table.column(c, anchor=CENTER, width=110)

    # ---------- LOAD SALES ----------
    def load_sales():
        table.delete(*table.get_children())
        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT s.sale_date,
                   s.customer_name,
                   m.model_name,
                   s.source,
                   s.quantity,
                   s.total,
                   s.paid,
                   (s.total - s.paid) AS pending
            FROM sales s
            JOIN models m ON m.id = s.model_id
            ORDER BY s.id DESC
        """)
        rows = cur.fetchall()
        con.close()

        ts = tp = tpend = 0
        for r in rows:
            table.insert("", END, values=(
                r["sale_date"],
                r["customer_name"],
                r["model_name"],
                r["source"],
                r["quantity"],
                f"₹{r['total']:.2f}",
                f"₹{r['paid']:.2f}",
                f"₹{r['pending']:.2f}"
            ))
            ts += r["total"]
            tp += r["paid"]
            tpend += r["pending"]

        total_sales.set(f"₹{ts:.2f}")
        total_paid.set(f"₹{tp:.2f}")
        total_pending.set(f"₹{tpend:.2f}")

    load_sales()

    # ---------- NEW SALE ----------
    def new_sale_form():
        win = Toplevel(root)
        win.title("New Sale")
        win.geometry("520x500")
        win.configure(bg="#f8fafc")

        def lbl(t):
            Label(win, text=t, bg="#f8fafc").pack(pady=(8,2))

        # Customer
        lbl("Customer Name")
        cust = Entry(win, width=40); cust.pack()

        # Sale Type
        lbl("Sale Type")
        source_cb = ttk.Combobox(win, values=["PRODUCTION","READY"], state="readonly", width=25)
        source_cb.set("PRODUCTION")
        source_cb.pack()

        # Model
        lbl("Model")
        model_cb = ttk.Combobox(win, width=37, state="readonly")
        model_cb.pack()

        available_lbl = Label(win, text="Available: 0", bg="#f8fafc", font=("Segoe UI", 10, "bold"))
        available_lbl.pack(pady=(2,10))

        # Quantity
        lbl("Quantity")
        qty_e = Entry(win, width=15); qty_e.pack()

        # Total
        lbl("Total Amount")
        total_e = Entry(win, width=15); total_e.pack()

        # Paid
        lbl("Paid Amount")
        paid_e = Entry(win, width=15); paid_e.pack()

        # Load models
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT id, model_name FROM models")
        models = cur.fetchall()
        con.close()

        model_map = {m["model_name"]: m["id"] for m in models}
        model_cb["values"] = list(model_map.keys())

        # Update available stock
        def update_available(e=None):
            model_id = model_map.get(model_cb.get())
            source = source_cb.get()
            if model_id:
                con = get_db()
                cur = con.cursor()
                table = "production_stock" if source=="PRODUCTION" else "ready_stock"
                cur.execute(f"""
                    SELECT quantity FROM {table}
                    WHERE model_name = (SELECT model_name FROM models WHERE id=?)
                """, (model_id,))
                row = cur.fetchone()
                avail = row['quantity'] if row else 0
                available_lbl.config(text=f"Available: {avail}", fg="black")
                con.close()

        model_cb.bind("<<ComboboxSelected>>", update_available)
        source_cb.bind("<<ComboboxSelected>>", update_available)

        # Real-time quantity check
        def check_qty_limit(e=None):
            try:
                entered_qty = int(qty_e.get())
            except:
                return
            model_id = model_map.get(model_cb.get())
            source = source_cb.get()
            if model_id:
                con = get_db()
                cur = con.cursor()
                table = "production_stock" if source=="PRODUCTION" else "ready_stock"
                cur.execute(f"""
                    SELECT quantity FROM {table}
                    WHERE model_name = (SELECT model_name FROM models WHERE id=?)
                """, (model_id,))
                row = cur.fetchone()
                avail = row['quantity'] if row else 0
                con.close()
                if entered_qty > avail:
                    available_lbl.config(text=f"⚠ Available: {avail} – Too High!", fg="red")
                else:
                    available_lbl.config(text=f"Available: {avail}", fg="black")

        qty_e.bind("<KeyRelease>", check_qty_limit)

        # Save sale
        def save_sale():
            try:
                qty = int(qty_e.get())
                total = float(total_e.get())
                paid = float(paid_e.get())
            except:
                messagebox.showerror("Error", "Invalid numbers")
                return
            if not cust.get() or not model_cb.get():
                messagebox.showerror("Error", "Fill all fields")
                return

            model_id = model_map[model_cb.get()]
            source = source_cb.get()

            # Deduct stock
            ok, available = deduct_stock(model_id, qty, source)
            if not ok:
                messagebox.showerror("Stock Error", f"{source} stock available: {available}")
                return

            # Save sale in DB
            con = get_db()
            cur = con.cursor()
            cur.execute("""
                INSERT INTO sales
                (customer_name, model_id, quantity, total, paid, sale_date, source)
                VALUES (?, ?, ?, ?, ?, CURRENT_DATE, ?)
            """, (cust.get(), model_id, qty, total, paid, source))
            con.commit()
            con.close()

            messagebox.showinfo("Success", "Sale saved")
            win.destroy()
            load_sales()

        Button(win, text="💾 Save Sale", bg="#16a34a", fg="white",
               font=("Segoe UI",12,"bold"), padx=25, pady=8, command=save_sale).pack(pady=20)

    Button(top, text="+ New Sale", bg="#2563eb", fg="white",
           font=("Segoe UI",11,"bold"), bd=0, padx=22, pady=8,
           command=new_sale_form).pack(side=RIGHT, padx=15)
