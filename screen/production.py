from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db


def production_screen(root, go_dashboard=None):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#e5e7eb")  # Desktop grey

    # ================= TOP BAR =================
    top = Frame(root, bg="#1f2933", height=55)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(top, text="PRODUCTION ENTRY",
          bg="#1f2933", fg="white",
          font=("Segoe UI", 16, "bold"))\
          .pack(side=LEFT, padx=15)

    if go_dashboard:
        Button(top, text="◀ BACK",
               bg="#374151", fg="white",
               font=("Segoe UI",10,"bold"),
               bd=0, padx=20, pady=6,
               command=go_dashboard)\
               .pack(side=RIGHT, padx=15)

    # ================= MAIN AREA =================
    main = Frame(root, bg="#e5e7eb")
    main.pack(fill=BOTH, expand=True, padx=10, pady=10)

    # ================= LEFT PANEL (FORM) =================
    left = Frame(main, bg="white", relief=RIDGE, bd=2)
    left.pack(side=LEFT, fill=Y, padx=(0,8))

    Label(left, text="Production Details",
          bg="#f3f4f6",
          font=("Segoe UI", 11, "bold"),
          anchor="w")\
          .pack(fill=X, padx=5, pady=(5,2))

    form = Frame(left, bg="white")
    form.pack(padx=10, pady=10, anchor="w")

    Label(form, text="Model No:", bg="white",
          font=("Segoe UI",10,"bold"))\
          .grid(row=0, column=0, sticky="w", pady=5)
    model_cb = ttk.Combobox(form, width=22, state="readonly")
    model_cb.grid(row=0, column=1, pady=5, padx=8)

    Label(form, text="Quantity:", bg="white",
          font=("Segoe UI",10,"bold"))\
          .grid(row=1, column=0, sticky="w", pady=5)
    qty_var = IntVar(value=1)
    Entry(form, textvariable=qty_var, width=10)\
        .grid(row=1, column=1, sticky="w", padx=8)

    # ================= RIGHT PANEL (TABLES) =================
    right = Frame(main, bg="#e5e7eb")
    right.pack(side=LEFT, fill=BOTH, expand=True)

    def section(parent, title):
        f = Frame(parent, bg="white", relief=RIDGE, bd=2)
        Label(f, text=title,
              bg="#f3f4f6",
              font=("Segoe UI", 11, "bold"),
              anchor="w")\
              .pack(fill=X)
        return f

    # ---------- MATERIALS ----------
    mat_sec = section(right, "Materials")
    mat_sec.pack(fill=X, pady=(0,6))

    mats_table = ttk.Treeview(mat_sec,
        columns=("Material","Qty","Unit"),
        show="headings", height=6)
    for c in ("Material","Qty","Unit"):
        mats_table.heading(c, text=c)
        mats_table.column(c, anchor="center", width=150)
    mats_table.pack(fill=X, padx=5, pady=5)

    # ---------- LABOUR ----------
    lab_sec = section(right, "Labour")
    lab_sec.pack(fill=X, pady=(0,6))

    labour_table = ttk.Treeview(lab_sec,
        columns=("Worker","Work","Charge"),
        show="headings", height=5)
    for c in ("Worker","Work","Charge"):
        labour_table.heading(c, text=c)
        labour_table.column(c, anchor="center", width=160)
    labour_table.pack(fill=X, padx=5, pady=5)

    # ---------- EXTRAS ----------
    ext_sec = section(right, "Extra Costs")
    ext_sec.pack(fill=X)

    extra_table = ttk.Treeview(ext_sec,
        columns=("Title","Type","Amount"),
        show="headings", height=5)
    for c in ("Title","Type","Amount"):
        extra_table.heading(c, text=c)
        extra_table.column(c, anchor="center", width=160)
    extra_table.pack(fill=X, padx=5, pady=5)

    # ================= BOTTOM BAR =================
    bottom = Frame(root, bg="#1f2933", height=55)
    bottom.pack(fill=X)
    bottom.pack_propagate(False)

    total_var = StringVar(value="0")

    Label(bottom, text="TOTAL ₹ :",
          bg="#1f2933", fg="white",
          font=("Segoe UI", 12, "bold"))\
          .pack(side=LEFT, padx=15)

    Label(bottom, textvariable=total_var,
          bg="#1f2933", fg="#22c55e",
          font=("Segoe UI", 14, "bold"))\
          .pack(side=LEFT)

    Button(bottom, text="PRODUCE",
           bg="#16a34a", fg="white",
           font=("Segoe UI",11,"bold"),
           bd=0, padx=35, pady=8)\
           .pack(side=RIGHT, padx=15)

    # ================= DATA LOGIC =================

    def load_models():
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT model_no FROM models ORDER BY model_no")
        model_cb["values"] = [r["model_no"] for r in cur.fetchall()]
        con.close()

    def show_model(event=None):
        mats_table.delete(*mats_table.get_children())
        labour_table.delete(*labour_table.get_children())
        extra_table.delete(*extra_table.get_children())
        total_var.set("0")

        con = get_db()
        cur = con.cursor()

        cur.execute("SELECT id FROM models WHERE model_no=?", (model_cb.get(),))
        r = cur.fetchone()
        if not r:
            con.close()
            return
        model_id = r["id"]

        cur.execute("SELECT material_name, quantity, unit FROM model_materials WHERE model_id=?", (model_id,))
        for m in cur.fetchall():
            mats_table.insert("", END, values=(m["material_name"], m["quantity"], m["unit"]))

        cur.execute("SELECT worker_name, work, amount FROM model_labour_log WHERE model_id=?", (model_id,))
        for l in cur.fetchall():
            labour_table.insert("", END, values=(l["worker_name"], l["work"], l["amount"]))

        cur.execute("SELECT title, extra_type, amount FROM model_extras WHERE model_id=?", (model_id,))
        for e in cur.fetchall():
            extra_table.insert("", END, values=(e["title"], e["extra_type"], e["amount"]))

        cur.execute("SELECT grand_total FROM model_cost_summary WHERE model_id=?", (model_id,))
        t = cur.fetchone()
        if t:
            total_var.set(round(t["grand_total"], 2))

        con.close()

    model_cb.bind("<<ComboboxSelected>>", show_model)

    def produce():
        model_no = model_cb.get()
        qty = qty_var.get()

        if not model_no or qty <= 0:
            messagebox.showerror("Error", "Invalid input")
            return

        con = get_db()
        cur = con.cursor()

        cur.execute("SELECT id FROM models WHERE model_no=?", (model_no,))
        model_id = cur.fetchone()["id"]

        cur.execute("INSERT INTO production (model_id, quantity) VALUES (?,?)", (model_id, qty))
        production_id = cur.lastrowid

        cur.execute("SELECT worker_name, work, amount FROM model_labour_log WHERE model_id=?", (model_id,))
        for l in cur.fetchall():
            cur.execute("""
                INSERT INTO production_labour
                (production_id, worker_name, work, amount, date)
                VALUES (?,?,?,?,DATE('now'))
            """, (production_id, l["worker_name"], l["work"], l["amount"] * qty))

        con.commit()
        con.close()

        messagebox.showinfo("Success", f"{qty} × {model_no} produced successfully")

    # bind produce button
    for w in bottom.winfo_children():
        if isinstance(w, Button) and w["text"] == "PRODUCE":
            w.config(command=produce)

    load_models()
