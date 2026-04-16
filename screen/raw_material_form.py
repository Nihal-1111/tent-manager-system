from tkinter import *
from tkinter import ttk, messagebox
from database.db import db_cursor, add_raw_material_stock_with_cursor
from datetime import date

UNITS = ["Meter", "Cm", "Inch", "Kg", "Pcs", "SqMeter"]

def raw_material_form(root, go_back=None):
    for w in root.winfo_children():
        w.destroy()

    root.geometry("1450x750")
    root.configure(bg="#f4f5f7")

    # ================= SCROLLABLE CANVAS =================
    canvas = Canvas(root, bg="#f4f5f7")
    scrollbar = Scrollbar(root, orient=VERTICAL, command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side=RIGHT, fill=Y)
    canvas.pack(side=LEFT, fill=BOTH, expand=True)

    content = Frame(canvas, bg="#f4f5f7")
    canvas.create_window((0,0), window=content, anchor="nw")
    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    # ================= HEADER =================
    header = Frame(content, bg="white", height=60)
    header.pack(fill=X)
    header.pack_propagate(False)

    Label(header, text="Raw Material Purchase", bg="white",
          font=("Segoe UI",18,"bold")).pack(side=LEFT, padx=25)

    Button(header, text="⬅ Back",
           command=go_back if go_back else root.destroy,
           bg="#e5e7eb", bd=0, padx=15, pady=6)\
        .pack(side=RIGHT, padx=20)

    # ================= SUPPLIER =================
    box1 = LabelFrame(content, text="Supplier / Bill", padx=15, pady=10)
    box1.pack(fill=X, padx=20, pady=10)

    Label(box1, text="Supplier").grid(row=0, column=0, sticky=W)
    supplier_cb = ttk.Combobox(box1, width=38, state="readonly")
    supplier_cb.grid(row=0, column=1, padx=10)

    # SAFE LOAD SUPPLIERS
    with db_cursor() as (con, cur):
        cur.execute("SELECT supplier_name FROM suppliers ORDER BY supplier_name")
        supplier_list = [r["supplier_name"] for r in cur.fetchall()]
        supplier_cb["values"] = supplier_list

    # ================= MATERIAL INFO =================
    seg1 = LabelFrame(content, text="Material Info", padx=15, pady=10)
    seg1.pack(fill=X, padx=20, pady=8)

    Label(seg1, text="Material Name").grid(row=0, column=0)
    mat_name = Entry(seg1, width=35)
    mat_name.grid(row=0, column=1, padx=10)

    Label(seg1, text="Quality").grid(row=0, column=2)
    quality = Entry(seg1, width=25)
    quality.grid(row=0, column=3, padx=10)

    Label(seg1, text="HSN").grid(row=0, column=4)
    hsn = Entry(seg1, width=20)
    hsn.grid(row=0, column=5, padx=10)

    # ================= UOM TYPE =================
    seg2 = LabelFrame(content, text="UOM Type", padx=15, pady=10)
    seg2.pack(fill=X, padx=20, pady=8)

    uom_type = StringVar(value="PRIMARY")
    ttk.Radiobutton(seg2, text="Primary", variable=uom_type,
                    value="PRIMARY").grid(row=0,column=0)
    ttk.Radiobutton(seg2, text="Secondary", variable=uom_type,
                    value="SECONDARY").grid(row=0,column=1)

    # ================= QTY & RATE =================
    seg3 = LabelFrame(content, text="Quantity & Rate", padx=15, pady=10)
    seg3.pack(fill=X, padx=20, pady=8)

    Label(seg3, text="Primary Unit").grid(row=0, column=0)
    punit = ttk.Combobox(seg3, values=UNITS, width=12, state="readonly")
    punit.set("Meter")
    punit.grid(row=0, column=1, padx=10)

    Label(seg3, text="Primary Qty").grid(row=0, column=2)
    pqty = Entry(seg3, width=15)
    pqty.grid(row=0, column=3, padx=10)

    Label(seg3, text="Secondary Unit").grid(row=0, column=4)
    sunit = ttk.Combobox(seg3, values=UNITS, width=12, state="readonly")
    sunit.set("Kg")
    sunit.grid(row=0, column=5, padx=10)

    Label(seg3, text="Secondary Qty").grid(row=0, column=6)
    sqty = Entry(seg3, width=15)
    sqty.grid(row=0, column=7, padx=10)

    Label(seg3, text="Fold %").grid(row=1,column=0)
    fold_loss = Entry(seg3,width=15)
    fold_loss.insert(0,"0")
    fold_loss.grid(row=1,column=1,padx=10)

    Label(seg3,text="Net mtr").grid(row=1,column=2)
    net_mtr = Entry(seg3,width=15)
    net_mtr.grid(row=1,column=3,padx=10)

    Label(seg3,text="Net Qty").grid(row=1,column=4)
    netqty = Entry(seg3,width=15)
    netqty.grid(row=1,column=5,padx=10)

    Label(seg3,text="Rate").grid(row=1,column=6)
    rate = Entry(seg3,width=15)
    rate.grid(row=1,column=7,padx=10)

    Label(seg3,text="GST %").grid(row=1,column=8)
    gst = Entry(seg3,width=10)
    gst.insert(0,"18")
    gst.grid(row=1,column=9,padx=10)

    Label(seg3,text="Amount").grid(row=1,column=10)
    amount = Entry(seg3,width=15)
    amount.grid(row=1,column=11,padx=10)

    # ================= HELPERS =================
    def safe_float(v):
        try:
            return float(v)
        except:
            return 0.0

    def calc_net_and_amount(*args):
        qty = safe_float(pqty.get())
        sq = safe_float(sqty.get())
        fold = safe_float(fold_loss.get())
        rt = safe_float(rate.get())
        gstp = safe_float(gst.get())

        # ---- FOLD ONLY ON METER + PRIMARY ----
        net_m = qty
        if uom_type.get() == "PRIMARY" and punit.get() == "Meter":
            net_m = (qty * fold / 100)

        net_mtr.delete(0, END)
        net_mtr.insert(0, round(net_m, 3))

        # ---- NET QTY ----
        net_q = sq
        netqty.delete(0, END)
        netqty.insert(0, round(net_q, 3))

        # ---- RATE BASE ----
        if uom_type.get() == "PRIMARY":
            base_qty = net_m
        else:
            base_qty = net_q

        amt = base_qty * rt
        amt += amt * gstp / 100

        amount.delete(0, END)
        amount.insert(0, round(amt, 2))

    for e in (pqty, sqty, rate, gst, fold_loss):
        e.bind("<KeyRelease>", calc_net_and_amount)

    uom_type.trace_add("write", lambda *a: calc_net_and_amount())

    # ================= TABLE =================
    frame_tree = Frame(content)
    frame_tree.pack(fill=BOTH, expand=True, padx=20, pady=10)

    cols = ("Material","Quality","HSN","UOM Type",
            "P qty","P unit","S qty","S unit",
            "Net mtr","Net Qty","Rate","GST","Amount")

    tree = ttk.Treeview(frame_tree, columns=cols, show="headings")
    tree.pack(fill=BOTH, expand=True)

    for c in cols:
        tree.heading(c,text=c)
        tree.column(c,width=120,anchor=CENTER)

    # ================= ADD ITEM =================
    def add_item():
        if not mat_name.get().strip():
            messagebox.showerror("Error", "Please enter Material Name!")
            return

        if safe_float(pqty.get()) == 0 and safe_float(sqty.get()) == 0:
            messagebox.showerror("Error", "Please enter Primary or Secondary Quantity!")
            return

        tree.insert("",END,values=(
            mat_name.get(),quality.get(),hsn.get(),
            uom_type.get(),
            pqty.get(),punit.get(),
            sqty.get(),sunit.get(),
            net_mtr.get(),netqty.get(),
            rate.get(),gst.get(),amount.get()
        ))

        for e in (mat_name,quality,hsn,pqty,sqty,net_mtr,netqty,rate,amount):
            e.delete(0,END)

    Button(seg3,text="➕ Add Item",bg="#2563eb",fg="white",
           command=add_item).grid(row=2,column=11,pady=10)

    # ================= SAVE =================
    def save_data():
        if not supplier_cb.get():
            messagebox.showerror("Error","Please select a supplier!")
            return

        if not tree.get_children():
            messagebox.showerror("Error","Please add at least one material before saving!")
            return

        with db_cursor() as (con,cur):
            cur.execute("SELECT id FROM suppliers WHERE supplier_name=?",(supplier_cb.get(),))
            supplier_id = cur.fetchone()["id"]

            for r in tree.get_children():
                values = tree.item(r)['values']

                material_name = values[0]
                pqty_val  = safe_float(values[4])
                sqty_val  = safe_float(values[6])
                netqty_val = safe_float(values[9])

                cur.execute("SELECT id FROM raw_materials WHERE name=?",(material_name,))
                mrow = cur.fetchone()
                if not mrow:
                    cur.execute(
                        "INSERT INTO raw_materials (name, min_qty, unit) VALUES (?,?,?)",
                        (material_name, 0, values[5])
                    )

                cur.execute("""
                    INSERT INTO raw_material_purchases
                    (supplier_id, bill_no, material_name, quality, hsn_code,
                     primary_qty, secondary_qty, net_qty, rate, gst, amount, purchase_date)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                """,(
                    supplier_id,"",material_name,values[1],values[2],
                    pqty_val,sqty_val,netqty_val,
                    safe_float(values[10]),safe_float(values[11]),
                    safe_float(values[12]),date.today()
                ))

                add_raw_material_stock_with_cursor(
                    cur,
                    material_name = material_name,
                    supplier_id   = supplier_id,
                    primary_qty   = pqty_val,
                    secondary_qty = sqty_val
                )

        messagebox.showinfo("Success","Purchase + Stock Updated Successfully!")
        tree.delete(*tree.get_children())

    Button(content,text="💾 Save All",bg="#16a34a",fg="white",
           font=("Segoe UI",12,"bold"),
           command=save_data).pack(pady=15)
