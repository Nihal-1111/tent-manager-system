from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

# ================= STOCK DEDUCTION =================
def deduct_stock(model_id, qty, source):
    con = get_db()
    cur = con.cursor()
    table = "production_stock" if source == "PRODUCTION" else "ready_stock"

    # Get available stock
    cur.execute(f"""
        SELECT quantity FROM {table}
        WHERE model_name = (SELECT model_name FROM models WHERE id=?)
    """, (model_id,))
    row = cur.fetchone()
    available = row["quantity"] if row else 0

    if qty > available:
        con.close()
        return False, available

    # Deduct stock
    cur.execute(f"""
        UPDATE {table}
        SET quantity = quantity - ?
        WHERE model_name = (SELECT model_name FROM models WHERE id=?)
    """, (qty, model_id))
    con.commit()
    con.close()
    return True, available

# ================= NEW SALE FORM =================
def new_sale_form(root, refresh_sales=None):
    win = Toplevel(root)
    win.title("New Sale")
    win.geometry("520x500")
    win.configure(bg="#f8fafc")

    def lbl(t):
        Label(win, text=t, bg="#f8fafc").pack(pady=(8,2))

    # Customer
    lbl("Customer Name")
    cust = Entry(win, width=40)
    cust.pack()

    # Sale Type
    lbl("Sale Type")
    source_cb = ttk.Combobox(win, values=["PRODUCTION", "READY"], state="readonly", width=25)
    source_cb.set("PRODUCTION")
    source_cb.pack()

    # Model
    lbl("Model")
    model_cb = ttk.Combobox(win, width=37, state="readonly")
    model_cb.pack()

    # Available stock label
    available_lbl = Label(win, text="Available: 0", bg="#f8fafc", font=("Segoe UI", 10, "bold"))
    available_lbl.pack(pady=(2,10))

    # Quantity
    lbl("Quantity")
    qty_e = Entry(win, width=15)
    qty_e.pack()

    # Total
    lbl("Total Amount")
    total_e = Entry(win, width=15)
    total_e.pack()

    # Paid
    lbl("Paid Amount")
    paid_e = Entry(win, width=15)
    paid_e.pack()

    # Load Models
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT id, model_name FROM models")
    models = cur.fetchall()
    con.close()

    model_map = {m["model_name"]: m["id"] for m in models}
    model_cb["values"] = list(model_map.keys())

    # ===== Step 1: Update Available Stock =====
    def update_available(e=None):
        model_id = model_map.get(model_cb.get())
        source = source_cb.get()
        if model_id:
            con = get_db()
            cur = con.cursor()
            table = "production_stock" if source == "PRODUCTION" else "ready_stock"
            cur.execute(f"""
                SELECT quantity FROM {table}
                WHERE model_name = (SELECT model_name FROM models WHERE id=?)
            """, (model_id,))
            row = cur.fetchone()
            available = row['quantity'] if row else 0
            available_lbl.config(text=f"Available: {available}", fg="black")
            con.close()

    model_cb.bind("<<ComboboxSelected>>", update_available)
    source_cb.bind("<<ComboboxSelected>>", update_available)

    # ===== Step 2: Realtime Quantity Check =====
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
            table = "production_stock" if source == "PRODUCTION" else "ready_stock"
            cur.execute(f"""
                SELECT quantity FROM {table}
                WHERE model_name = (SELECT model_name FROM models WHERE id=?)
            """, (model_id,))
            row = cur.fetchone()
            available = row['quantity'] if row else 0
            con.close()
            if entered_qty > available:
                available_lbl.config(text=f"⚠ Available: {available} – Too High!", fg="red")
            else:
                available_lbl.config(text=f"Available: {available}", fg="black")

    qty_e.bind("<KeyRelease>", check_qty_limit)

    # ===== Step 3: Save Sale =====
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

        # Check stock before saving
        con = get_db()
        cur = con.cursor()
        table = "production_stock" if source == "PRODUCTION" else "ready_stock"
        cur.execute(f"""
            SELECT quantity FROM {table}
            WHERE model_name = (SELECT model_name FROM models WHERE id=?)
        """, (model_id,))
        row = cur.fetchone()
        available = row['quantity'] if row else 0
        con.close()

        if qty > available:
            messagebox.showerror("Stock Error", f"{source} stock available: {available}")
            return

        # Deduct stock
        ok, _ = deduct_stock(model_id, qty, source)
        if not ok:
            messagebox.showerror("Stock Error", f"{source} stock available: {available}")
            return

        # Insert into sales table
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

        # Refresh sales table on main screen
        if refresh_sales:
            refresh_sales()

    Button(
        win, text="💾 Save Sale",
        bg="#16a34a", fg="white",
        font=("Segoe UI", 12, "bold"),
        padx=25, pady=8,
        command=save_sale
    ).pack(pady=20)
