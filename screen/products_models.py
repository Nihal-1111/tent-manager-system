from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db

ACTIVE_TAB = "models"

# ================= THEME =================
def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure("Treeview",
        background="white",
        foreground="#0f172a",
        rowheight=34,
        fieldbackground="white",
        font=("Segoe UI", 10)
    )

    style.configure("Treeview.Heading",
        background="#f1f5f9",
        foreground="#0f172a",
        font=("Segoe UI", 10, "bold")
    )

    style.map("Treeview",
        background=[("selected", "#ff7a00")],
        foreground=[("selected", "white")]
    )

# ================= MODEL DETAILS POPUP =================
def show_model_details(root, model_no, refresh_callback):
    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT
            m.id,
            m.model_no,
            m.model_name,
            p.name AS product_name,
            m.cost_price,
            m.sell_price,
            m.image_path,
            IFNULL(cs.grand_total,0) AS total
        FROM models m
        LEFT JOIN products p ON p.id = m.product_id
        LEFT JOIN model_cost_summary cs ON cs.model_id = m.id
        WHERE m.model_no = ?
    """, (model_no,))

    r = cur.fetchone()
    con.close()

    if not r:
        messagebox.showerror("Error", "Model not found")
        return

    win = Toplevel(root)
    win.title("Model Details")
    win.geometry("650x500")
    win.configure(bg="white")

    Label(win, text="MODEL DETAILS",
          font=("Segoe UI",16,"bold"),
          bg="white").pack(pady=10)

    info = Frame(win, bg="white")
    info.pack(fill=X, padx=20)

    fields = [
        ("Model No", r["model_no"]),
        ("Model Name", r["model_name"]),
        ("Product", r["product_name"]),
        ("Cost Price", f"₹{r['cost_price']}"),
        ("Sell Price", f"₹{r['sell_price']}"),
        ("Grand Total", f"₹{r['total']}"),
    ]

    for i,(k,v) in enumerate(fields):
        Label(info, text=k, bg="white",
              font=("Segoe UI",10,"bold"),
              width=15, anchor="w").grid(row=i, column=0, pady=6, sticky="w")
        Label(info, text=v, bg="white",
              font=("Segoe UI",10),
              anchor="w").grid(row=i, column=1, pady=6, sticky="w")

    # ---------- PHOTO ----------
    if r["image_path"]:
        try:
            from PIL import Image, ImageTk
            img = Image.open(r["image_path"])
            img.thumbnail((220,220))
            photo = ImageTk.PhotoImage(img)
            lbl = Label(win, image=photo, bg="white")
            lbl.image = photo
            lbl.pack(pady=10)
        except Exception as e:
            Label(win, text="Photo load failed", bg="white").pack()

    # ---------- DELETE BUTTON ----------
    def delete_model():
        if not messagebox.askyesno("Confirm Delete",
                                   f"Delete Model {r['model_no']} ?\nThis will remove all related data."):
            return

        con = get_db()
        cur = con.cursor()

        # Delete in proper order
        cur.execute("DELETE FROM model_materials WHERE model_id=?", (r["id"],))
        cur.execute("DELETE FROM model_labour_log WHERE model_id=?", (r["id"],))
        cur.execute("DELETE FROM model_extras WHERE model_id=?", (r["id"],))
        cur.execute("DELETE FROM model_cost_summary WHERE model_id=?", (r["id"],))
        cur.execute("DELETE FROM production WHERE model_id=?", (r["id"],))
        cur.execute("DELETE FROM models WHERE id=?", (r["id"],))

        con.commit()
        con.close()

        messagebox.showinfo("Deleted", "Model deleted successfully")
        win.destroy()
        refresh_callback()

    Button(win, text="🗑 DELETE MODEL",
           bg="#dc2626", fg="white",
           font=("Segoe UI",11,"bold"),
           command=delete_model).pack(pady=10)

# ================= MAIN SCREEN =================
def products_models_screen(
        root,
        open_model_form,
        open_worker_form,
        go_dashboard=None):

    global ACTIVE_TAB

    for w in root.winfo_children():
        w.destroy()

    apply_theme(root)
    root.configure(bg="#f8fafc")

    # ================= TOP BAR =================
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    models_btn = Button(top, text="Models",
        font=("Segoe UI",11,"bold"), bd=0,
        command=lambda: switch_tab("models"))
    models_btn.pack(side=LEFT, padx=15)

    workers_btn = Button(top, text="Workers",
        font=("Segoe UI",11,"bold"), bd=0,
        command=lambda: switch_tab("workers"))
    workers_btn.pack(side=LEFT)

    add_btn = Button(top, bg="#ff7a00", fg="white",
        font=("Segoe UI",11,"bold"), bd=0)
    add_btn.pack(side=RIGHT, padx=15)

    if go_dashboard:
        Button(top, text="⬅ Dashboard",
            bg="#64748b", fg="white",
            font=("Segoe UI",11,"bold"),
            command=go_dashboard).pack(side=RIGHT)

    # ================= FILTER BAR =================
    bar = Frame(root, bg="#f8fafc")
    bar.pack(fill=X, padx=20, pady=10)

    worker_var = StringVar(value="All")
    search_var = StringVar()

    Label(bar, text="Worker:", bg="#f8fafc").pack(side=LEFT)
    worker_cb = ttk.Combobox(bar,
        textvariable=worker_var,
        state="readonly",
        width=20)
    worker_cb.pack(side=LEFT, padx=10)

    Label(bar, text="Search:", bg="#f8fafc").pack(side=LEFT)
    Entry(bar, textvariable=search_var, width=25)\
        .pack(side=LEFT, padx=10)

    # ================= CARD =================
    card = Frame(root, bg="white",
        highlightbackground="#e5e7eb",
        highlightthickness=1)
    card.pack(fill=BOTH, expand=True, padx=20, pady=10)

    header = Frame(card, bg="white")
    header.pack(fill=X, padx=16, pady=10)

    title_label = Label(header,
        bg="white",
        font=("Segoe UI", 13, "bold"))
    title_label.pack(side=LEFT)

    subtitle_label = Label(header,
        bg="white",
        fg="#64748b",
        font=("Segoe UI", 10))
    subtitle_label.pack(side=LEFT, padx=8)

    table_frame = Frame(card, bg="white")
    table_frame.pack(fill=BOTH, expand=True, padx=16, pady=10)

    # ================= DB LOADERS =================
    def load_models():
        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT
                m.model_no,
                m.model_name,
                IFNULL(cs.material_total,0) AS material,
                IFNULL(cs.labour_total,0) AS labour,
                IFNULL(cs.extra_total,0) AS extra,
                IFNULL(cs.grand_total,0) AS total,
                m.sell_price
            FROM models m
            LEFT JOIN model_cost_summary cs
                ON cs.model_id = m.id
            ORDER BY m.id DESC
        """)
        rows = cur.fetchall()
        con.close()
        return rows

    def load_worker_logs():
        con = get_db()
        cur = con.cursor()
        cur.execute("""
            SELECT
                worker_name,
                model_no,
                product_name,
                work,
                amount,
                date
            FROM model_labour_log
            ORDER BY id DESC
        """)
        rows = cur.fetchall()
        con.close()
        return rows

    def load_worker_dropdown():
        names = ["All"]
        for r in load_worker_logs():
            if r["worker_name"] not in names:
                names.append(r["worker_name"])
        worker_cb["values"] = names
        worker_cb.current(0)

    # ================= BUILD TABLE =================
    def build_table():
        for w in table_frame.winfo_children():
            w.destroy()

        q = search_var.get().lower()

        # ---------- MODELS TAB ----------
        if ACTIVE_TAB == "models":
            title_label.config(text="Models Cost Summary")
            subtitle_label.config(
                text="Material | Labour | Extra | Grand Total")

            tree = ttk.Treeview(
                table_frame,
                columns=("model","name","mat","lab","extra","total","sell"),
                show="headings"
            )

            cols = [
                ("model","MODEL NO",130),
                ("name","MODEL NAME",200),
                ("mat","MATERIAL ₹",120),
                ("lab","LABOUR ₹",120),
                ("extra","EXTRA ₹",120),
                ("total","TOTAL ₹",140),
                ("sell","SELL ₹",120),
            ]

            for c,t,w in cols:
                tree.heading(c, text=t)
                tree.column(c, width=w, anchor="center")

            for r in load_models():
                text = f"{r['model_no']} {r['model_name']}".lower()
                if q in text:
                    tree.insert("", END, values=(
                        r["model_no"],
                        r["model_name"],
                        f"₹{r['material']}",
                        f"₹{r['labour']}",
                        f"₹{r['extra']}",
                        f"₹{r['total']}",
                        f"₹{r['sell_price']}",
                    ))

            tree.pack(fill=BOTH, expand=True)

            # DOUBLE CLICK
            def on_double_click(event):
                sel = tree.focus()
                if not sel:
                    return
                vals = tree.item(sel, "values")
                model_no = vals[0]
                show_model_details(root, model_no, build_table)

            tree.bind("<Double-1>", on_double_click)

        # ---------- WORKERS TAB ----------
        else:
            title_label.config(text="Worker Wise Labour Record")
            subtitle_label.config(text="Each worker work history")

            tree = ttk.Treeview(
                table_frame,
                columns=("worker","model","product","work","amt","date"),
                show="headings"
            )

            cols = [
                ("worker","WORKER",160),
                ("model","MODEL NO",120),
                ("product","PRODUCT",200),
                ("work","WORK",160),
                ("amt","AMOUNT ₹",120),
                ("date","DATE",120),
            ]

            for c,t,w in cols:
                tree.heading(c, text=t)
                tree.column(c, width=w, anchor="center")

            for r in load_worker_logs():
                if worker_var.get() != "All" and r["worker_name"] != worker_var.get():
                    continue

                text = f"{r['worker_name']} {r['model_no']}".lower()
                if q in text:
                    tree.insert("", END, values=(
                        r["worker_name"],
                        r["model_no"],
                        r["product_name"],
                        r["work"],
                        f"₹{r['amount']}",
                        r["date"]
                    ))

            tree.pack(fill=BOTH, expand=True)

    # ================= TAB SWITCH =================
    def switch_tab(tab):
        global ACTIVE_TAB
        ACTIVE_TAB = tab

        if tab == "models":
            models_btn.config(bg="#ff7a00", fg="white")
            workers_btn.config(bg="#e5e7eb", fg="#0f172a")
            add_btn.config(text="+ Add Model",
                           command=open_model_form)
            worker_cb.config(state="disabled")
        else:
            workers_btn.config(bg="#ff7a00", fg="white")
            models_btn.config(bg="#e5e7eb", fg="#0f172a")
            add_btn.config(text="+ Add Worker",
                           command=open_worker_form)
            worker_cb.config(state="readonly")

        build_table()

    # ================= EVENTS =================
    search_var.trace_add("write", lambda *_: build_table())
    worker_cb.bind("<<ComboboxSelected>>", lambda e: build_table())

    load_worker_dropdown()
    switch_tab("models")
