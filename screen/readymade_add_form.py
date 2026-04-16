from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
from datetime import date

def readymade_add_form(root, go_back=None):

    for w in root.winfo_children():
        w.destroy()

    root.geometry("1000x700")
    root.configure(bg="#f8fafc")

    # ===== HEADER =====
    header = Frame(root, bg="#1e293b", height=55)
    header.pack(fill=X)

    Label(
        header,
        text="Add Readymade Stock (Bill Entry)",
        bg="#1e293b",
        fg="white",
        font=("Segoe UI", 16, "bold")
    ).pack(side=LEFT, padx=20)

    Button(
        header, text="⬅ Back",
        command=go_back,
        bg="#334155", fg="white", bd=0, padx=15
    ).pack(side=RIGHT, padx=20)

    # ===== FORM =====
    form = Frame(root, bg="white", padx=30, pady=25)
    form.pack(pady=20)

    fields = [
        ("Item Name", "item"),
        ("Quantity", "qty"),
        ("Price", "price"),
        ("Seller Name", "seller"),
        ("Phone", "phone"),
        ("Bill No", "bill"),
        ("HSN Code", "hsn"),
        ("GST %", "gst")
    ]

    entries = {}

    for i, (label, key) in enumerate(fields):
        Label(form, text=label, bg="white").grid(row=i, column=0, sticky="w", pady=6)
        e = Entry(form, width=30)
        e.grid(row=i, column=1, pady=6)
        entries[key] = e

    # ===== SAVE =====
    def save():
        try:
            item = entries["item"].get().strip()
            qty = int(entries["qty"].get())
            price = float(entries["price"].get() or 0)
            gst = float(entries["gst"].get() or 0)
        except:
            messagebox.showerror("Error", "Invalid number fields")
            return

        if not item:
            messagebox.showerror("Error", "Item name required")
            return

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            INSERT INTO readymade_stock
            (item_name, quantity, price, seller_name, phone,
             bill_no, bill_date, hsn_code, gst)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item, qty, price,
            entries["seller"].get(),
            entries["phone"].get(),
            entries["bill"].get(),
            date.today().isoformat(),
            entries["hsn"].get(),
            gst
        ))

        con.commit()
        con.close()

        messagebox.showinfo("Success", "Readymade stock added")
        refresh_history()  # refresh table after adding
        for e in entries.values():  # clear form
            e.delete(0, END)

    Button(
        form, text="Save Bill",
        bg="#2563eb", fg="white",
        width=18, pady=6,
        command=save
    ).grid(row=len(fields), column=1, pady=20)

    # ===== HISTORY TABLE =====
    history_frame = Frame(root, bg="white", padx=10, pady=10)
    history_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)

    Label(history_frame, text="Readymade Stock History", bg="white",
          font=("Segoe UI", 14, "bold")).pack(anchor="w")

    columns = ("id", "item_name", "quantity", "price", "seller_name", "bill_no", "bill_date")
    tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)
    tree.pack(fill=BOTH, expand=True, pady=10)

    for col in columns:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=120, anchor="center")

    # ===== REFRESH FUNCTION =====
    def refresh_history():
        for row in tree.get_children():
            tree.delete(row)
        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT id, item_name, quantity, price, seller_name, bill_no, bill_date
            FROM readymade_stock
            ORDER BY id DESC
        """)
        for r in cur.fetchall():
            tree.insert("", END, values=(r["id"], r["item_name"], r["quantity"],
                                         r["price"], r["seller_name"], r["bill_no"], r["bill_date"]))
        con.close()

    refresh_history()
