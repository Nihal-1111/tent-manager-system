from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

def worker_payment_screen(root, go_dashboard=None):
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f3f4f6")

    Label(root, text="WORKER PAYMENTS",
          font=("Segoe UI", 22, "bold"),
          bg="#f3f4f6").pack(pady=15)

    table_frame = Frame(root, bg="white",
                         highlightbackground="#e5e7eb",
                         highlightthickness=1)
    table_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

    columns = ("name", "total_pending", "jobs", "works")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings")

    for col, txt, w in [
        ("name", "Worker", 200),
        ("total_pending", "Total Pending (₹)", 180),
        ("jobs", "Total Jobs", 140),
        ("works", "Work Details", 420)
    ]:
        tree.heading(col, text=txt)
        tree.column(col, width=w, anchor="w")

    tree.pack(fill=BOTH, expand=True, padx=10, pady=10)

    def load_workers():
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                worker_name,
                IFNULL(SUM(amount),0) AS total_pending,
                COUNT(*) AS jobs
            FROM production_labour
            WHERE IFNULL(paid_status,'') != 'paid'
            GROUP BY worker_name
        """)

        rows = cur.fetchall()
        data = []

        for r in rows:
            worker = r["worker_name"]

            cur.execute("""
                SELECT work
                FROM production_labour
                WHERE worker_name=?
            """, (worker,))
            works = ", ".join([w["work"] for w in cur.fetchall()])

            data.append((
                worker,
                f"₹{round(r['total_pending'],2)}",
                r["jobs"],
                works
            ))

        con.close()
        return data

    def refresh_table():
        for row in tree.get_children():
            tree.delete(row)
        for r in load_workers():
            tree.insert("", END, values=r)

    refresh_table()

    def pay_worker():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a worker first")
            return

        worker_name = tree.item(selected)["values"][0]

        if not messagebox.askyesno(
            "Confirm Payment",
            f"Mark ALL pending payments of {worker_name} as PAID?"
        ):
            return

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            UPDATE production_labour
            SET paid_status='paid'
            WHERE worker_name=?
              AND IFNULL(paid_status,'') != 'paid'
        """, (worker_name,))

        con.commit()
        con.close()

        messagebox.showinfo("Success", f"{worker_name} marked as PAID")
        refresh_table()

    Button(root, text="💸 Pay Selected Worker",
           bg="#16a34a", fg="white",
           font=("Segoe UI", 12, "bold"),
           padx=20, pady=8,
           command=pay_worker).pack(pady=10)

    if go_dashboard:
        Button(root, text="⬅ Dashboard",
               bg="#64748b", fg="white",
               font=("Segoe UI", 12, "bold"),
               padx=20, pady=8,
               command=go_dashboard).pack(pady=5)
