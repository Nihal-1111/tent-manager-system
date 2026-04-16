from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

def supplier_master_screen(root, go_back):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    top = Frame(root, bg="white", height=60)
    top.pack(fill=X)

    Label(top, text="Supplier Master", font=("Segoe UI", 18, "bold"),
          bg="white").pack(side=LEFT, padx=20)

    Button(top, text="⬅ Back", command=go_back,
           bg="#0f172a", fg="white",
           bd=0, padx=14, pady=6).pack(side=RIGHT, padx=20)

    box = Frame(root, bg="#f8fafc")
    box.pack(padx=20, pady=10, fill=X)

    Label(box, text="Name").grid(row=0, column=0)
    name_e = Entry(box, width=25)
    name_e.grid(row=0, column=1, padx=10)

    Label(box, text="Mobile").grid(row=0, column=2)
    mobile_e = Entry(box, width=20)
    mobile_e.grid(row=0, column=3, padx=10)

    Label(box, text="Opening Credit").grid(row=0, column=4)
    opening_e = Entry(box, width=15)
    opening_e.grid(row=0, column=5, padx=10)

    def save_supplier():
        if not name_e.get():
            messagebox.showerror("Error", "Name required")
            return

        con = get_db()
        cur = con.cursor()

        try:
            cur.execute("""
                INSERT INTO suppliers(name, mobile, opening_balance)
                VALUES (?, ?, ?)
            """, (name_e.get(), mobile_e.get(), opening_e.get() or 0))

            supplier_id = cur.lastrowid

            # Opening balance as credit
            if opening_e.get():
                cur.execute("""
                    INSERT INTO supplier_ledger
                    (supplier_id, type, amount, remark)
                    VALUES (?, 'CR', ?, 'Opening Balance')
                """, (supplier_id, float(opening_e.get())))

            con.commit()
            messagebox.showinfo("Saved", "Supplier added")
            load_suppliers()

        except Exception as e:
            messagebox.showerror("DB Error", str(e))

        con.close()

    Button(box, text="SAVE", bg="#16a34a", fg="white",
           padx=20, pady=6, command=save_supplier).grid(row=0, column=6, padx=10)

    # ================= TABLE =================
    cols = ("id", "name", "mobile", "balance")
    tree = ttk.Treeview(root, columns=cols, show="headings", height=14)
    tree.pack(fill=BOTH, expand=True, padx=20, pady=10)

    for c in cols:
        tree.heading(c, text=c.upper())
        tree.column(c, width=200)

    def load_suppliers():
        tree.delete(*tree.get_children())
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT s.id, s.name, s.mobile,
            IFNULL(SUM(
                CASE WHEN l.type='CR' THEN l.amount
                     WHEN l.type='DR' THEN -l.amount END
            ),0) as balance
            FROM suppliers s
            LEFT JOIN supplier_ledger l ON s.id=l.supplier_id
            GROUP BY s.id
        """)

        for r in cur.fetchall():
            tree.insert("", END, values=r)

        con.close()

    load_suppliers()
