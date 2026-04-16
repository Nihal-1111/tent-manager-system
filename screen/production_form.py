from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
from datetime import date


def production_form_screen(root, go_back):

    # ---------- CLEAR ----------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f3f4f6")

    # ================= HEADER =================
    top = Frame(root, bg="white", height=60)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top, text="Add Production",
        font=("Segoe UI", 16, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=20)

    Button(
        top, text="⬅ Back",
        bg="#e5e7eb",
        font=("Segoe UI", 11),
        bd=0, padx=15, pady=6,
        command=go_back
    ).pack(side=RIGHT, padx=15)

    # ================= FORM =================
    form = Frame(root, bg="white")
    form.pack(padx=30, pady=30)

    Label(form, text="Model", bg="white",
          font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w", pady=8)

    model_cb = ttk.Combobox(form, width=32, state="readonly")
    model_cb.grid(row=0, column=1, pady=8)

    Label(form, text="Quantity", bg="white",
          font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=8)

    qty_ent = Entry(form, width=35)
    qty_ent.grid(row=1, column=1, pady=8)

    Label(form, text="Production Date", bg="white",
          font=("Segoe UI", 11)).grid(row=2, column=0, sticky="w", pady=8)

    date_ent = Entry(form, width=35)
    date_ent.insert(0, date.today().isoformat())
    date_ent.grid(row=2, column=1, pady=8)

    # ================= LOAD MODELS =================
    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT m.id, m.model_no, IFNULL(p.name,'-')
        FROM models m
        LEFT JOIN products p ON m.product_id = p.id
        ORDER BY m.model_no
    """)

    models = cur.fetchall()
    con.close()

    model_map = {
        f"{m[1]} ({m[2]})": m[0] for m in models
    }

    model_cb["values"] = list(model_map.keys())

    # ================= SAVE =================
    def save_production():

        if not model_cb.get() or not qty_ent.get():
            messagebox.showwarning("Missing", "All fields required")
            return

        try:
            qty = int(qty_ent.get())
            if qty <= 0:
                raise ValueError
        except:
            messagebox.showerror("Invalid", "Quantity must be positive number")
            return

        model_id = model_map[model_cb.get()]
        prod_date = date_ent.get()

        con = get_db()
        cur = con.cursor()

        try:
            # ---------- INSERT PRODUCTION ----------
            cur.execute("""
                INSERT INTO production (model_id, quantity, production_date)
                VALUES (?, ?, ?)
            """, (model_id, qty, prod_date))

            production_id = cur.lastrowid

            # ---------- FETCH MODEL MATERIALS ----------
            # model_materials:
            # model_id | material_id | primary_qty_per_unit | secondary_qty_per_unit

            cur.execute("""
                SELECT material_id,
                       primary_qty_per_unit,
                       secondary_qty_per_unit
                FROM model_materials
                WHERE model_id = ?
            """, (model_id,))

            materials = cur.fetchall()

            if not materials:
                raise Exception("No raw materials defined for this model")

            for material_id, per_p_qty, per_s_qty in materials:

                total_p = (per_p_qty or 0) * qty
                total_s = (per_s_qty or 0) * qty

                # ---------- CONSUME LOG ----------
                cur.execute("""
                    INSERT INTO production_material_consume
                    (production_id, material_id, primary_qty, secondary_qty)
                    VALUES (?, ?, ?, ?)
                """, (production_id, material_id, total_p, total_s))

                # ---------- RAW MATERIAL STOCK DEDUCTION ----------
                cur.execute("""
                    UPDATE raw_material_stock
                    SET
                        primary_qty   = primary_qty - ?,
                        secondary_qty = secondary_qty - ?
                    WHERE material_id = ?
                """, (total_p, total_s, material_id))

            con.commit()

        except Exception as e:
            con.rollback()
            con.close()
            messagebox.showerror("Production Failed", str(e))
            return

        con.close()
        messagebox.showinfo("Success", "Production added successfully")
        go_back()

    Button(
        form,
        text="💾 Save Production",
        bg="#16a34a",
        fg="white",
        font=("Segoe UI", 11),
        bd=0,
        padx=22,
        pady=8,
        command=save_production
    ).grid(row=3, column=1, pady=20, sticky="e")
