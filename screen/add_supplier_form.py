from tkinter import *
from tkinter import messagebox
from database.db import get_db


def add_supplier_form(root, go_back=None):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f3f4f6")

    # ================= HEADER =================
    top = Frame(root, bg="white", height=60)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top, text="Add Supplier",
        font=("Segoe UI", 16, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=20)

    Button(
        top, text="⬅ Back",
        bg="#e5e7eb",
        bd=0, padx=15, pady=6,
        command=go_back
    ).pack(side=RIGHT, padx=20)

    # ================= FORM =================
    body = Frame(root, bg="#f3f4f6")
    body.pack(pady=30)

    def field(label):
        Label(body, text=label, bg="#f3f4f6",
              font=("Segoe UI", 11)).pack(anchor="w")
        e = Entry(body, font=("Segoe UI", 11), width=40)
        e.pack(pady=5)
        return e

    company = field("Company Name *")
    supplier = field("Supplier Name *")
    phone = field("Phone Number")
    address = field("Address")

    opening = field("Opening Balance")
    paid = field("Paid Amount")

    # ================= STATUS =================
    status_var = StringVar(value="Pending")

    Label(body, text="Payment Status",
          bg="#f3f4f6",
          font=("Segoe UI", 11)).pack(anchor="w", pady=(10, 0))

    status_frame = Frame(body, bg="#f3f4f6")
    status_frame.pack(anchor="w")

    Radiobutton(
        status_frame, text="Pending",
        variable=status_var, value="Pending",
        bg="#f3f4f6"
    ).pack(side=LEFT)

    Radiobutton(
        status_frame, text="Paid",
        variable=status_var, value="Paid",
        bg="#f3f4f6"
    ).pack(side=LEFT, padx=10)

    # ================= SAVE =================
    def save_supplier():

        cname = company.get().strip()
        sname = supplier.get().strip()

        if not cname or not sname:
            messagebox.showerror("Error", "Company & Supplier name required")
            return

        try:
            opening_amt = float(opening.get() or 0)
            paid_amt = float(paid.get() or 0)
        except:
            messagebox.showerror("Error", "Amount must be numeric")
            return

        # Due calculation
        due_amt = opening_amt - paid_amt
        if due_amt < 0:
            due_amt = 0

        status = "Paid" if due_amt == 0 else "Pending"

        con = get_db()
        cur = con.cursor()

        # Duplicate supplier check
        cur.execute("SELECT id FROM suppliers WHERE supplier_name=?", (sname,))
        if cur.fetchone():
            messagebox.showerror("Duplicate", "Supplier already exists!")
            con.close()
            return

        try:
            cur.execute("""
                INSERT INTO suppliers
                (company_name, supplier_name, phone, address, opening_balance)
                VALUES (?, ?, ?, ?, ?)
            """, (
                cname,
                sname,
                phone.get().strip(),
                address.get().strip(),
                due_amt
            ))

            supplier_id = cur.lastrowid

            # ================= LEDGER ENTRY =================
            if opening_amt > 0:
                cur.execute("""
                    INSERT INTO supplier_ledger
                    (supplier_id, entry_date, description, debit, credit)
                    VALUES (?,?,?,?,?)
                """, (
                    supplier_id,
                    "Opening",
                    "Opening Balance",
                    opening_amt,
                    paid_amt
                ))

            con.commit()
            messagebox.showinfo(
                "Success",
                f"Supplier Added\nDue Amount: ₹{due_amt}"
            )

        except Exception as e:
            messagebox.showerror("DB Error", str(e))

        finally:
            con.close()

        if go_back:
            go_back()

    Button(
        body, text="💾 Save Supplier",
        bg="#16a34a", fg="white",
        font=("Segoe UI", 11, "bold"),
        bd=0, padx=20, pady=10,
        command=save_supplier
    ).pack(pady=20)
