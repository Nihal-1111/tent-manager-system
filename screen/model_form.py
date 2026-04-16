from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from datetime import date

from database.db import get_db

UNITS = ["meter", "cm", "inch", "kg", "pcs", "sq meter"]

# ---------- UNIT CONVERSION ----------
def convert_to_base(qty, unit):
    if unit == "cm":
        return qty / 100
    elif unit == "inch":
        return qty * 0.0254
    return qty


def model_form_screen(root, go_back=None):

    for w in root.winfo_children():
        w.destroy()

    root.state("zoomed")
    root.configure(bg="#f4f6f8")

    # ================= SCROLL =================
    container = Frame(root, bg="#f4f6f8")
    container.pack(fill=BOTH, expand=True)

    canvas = Canvas(container, bg="#f4f6f8", highlightthickness=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scroll = Frame(canvas, bg="#f4f6f8")

    scroll.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    window = canvas.create_window((0, 0), window=scroll, anchor="nw")
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(window, width=e.width))

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side=LEFT, fill=BOTH, expand=True)
    scrollbar.pack(side=RIGHT, fill=Y)

    # ================= MAIN =================
    main = Frame(scroll, bg="white", padx=25, pady=20)
    main.pack(fill=BOTH, expand=True, padx=20, pady=20)

    # ================= HEADER =================
    header = Frame(main, bg="white")
    header.pack(fill=X)

    if go_back:
        Button(header, text="⬅ Back", bg="#e5e7eb",
               command=go_back).pack(side=LEFT)

    Label(header, text="MODEL COSTING",
          font=("Segoe UI", 22, "bold"),
          bg="white").pack(side=LEFT, padx=20)

    # ================= PHOTO =================
    image_path = {"path": None}

    photo_frame = Frame(main, bg="white")
    photo_frame.pack(fill=X, pady=15)

    img_label = Label(photo_frame, bg="#f8fafc", relief=RIDGE,
                      width=20, height=10)
    img_label.pack(side=LEFT, padx=10)

    def add_photo():
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg")]
        )
        if path:
            image_path["path"] = path
            img = Image.open(path)
            img.thumbnail((150, 150))
            photo = ImageTk.PhotoImage(img)
            img_label.config(image=photo)
            img_label.image = photo

    Button(photo_frame, text="Add Photo",
           bg="#2563eb", fg="white",
           command=add_photo).pack(side=LEFT, padx=10)

    # ================= BASIC INFO =================
    basic = Frame(photo_frame, bg="white")
    basic.pack(side=LEFT, padx=20, fill=X, expand=True)

    Label(basic, text="Product").grid(row=0, column=0, sticky="w")
    product = Entry(basic, width=25)
    product.grid(row=0, column=1, padx=10)

    Label(basic, text="Model No").grid(row=0, column=2, sticky="w")
    model = Entry(basic, width=25)
    model.grid(row=0, column=3, padx=10)

    Label(basic, text="Sell Price ₹").grid(row=1, column=0, sticky="w")
    sell_price = Entry(basic, width=20)
    sell_price.grid(row=1, column=1, padx=10)

    # ================= DATA =================
    materials = []
    labours = []
    extras = []

    # ================= MATERIAL =================
    Label(main, text="Material", font=("Segoe UI", 14, "bold"), bg="white").pack(anchor="w", pady=10)

    mat = Frame(main, bg="white")
    mat.pack(fill=X)

    mat_name = Entry(mat, width=20)
    qty = Entry(mat, width=8)
    unit = ttk.Combobox(mat, values=UNITS, width=10, state="readonly")
    unit.set("meter")
    rate = Entry(mat, width=10)
    gst = Entry(mat, width=8)

    for i, w in enumerate([mat_name, qty, unit, rate, gst]):
        w.grid(row=0, column=i, padx=5)

    Button(mat, text="Add", bg="#2563eb", fg="white",
           command=lambda: add_material()).grid(row=0, column=5, padx=10)

    mat_table = ttk.Treeview(main, columns=("Name","Qty","Unit","Rate","GST","Total"),
                             show="headings", height=6)
    for c in mat_table["columns"]:
        mat_table.heading(c, text=c)
        mat_table.column(c, width=120, anchor="center")
    mat_table.pack(fill=X)

    # ================= LABOUR =================
    Label(main, text="Labour", font=("Segoe UI", 14, "bold"), bg="white").pack(anchor="w", pady=10)

    lab = Frame(main, bg="white")
    lab.pack(fill=X)

    lname = Entry(lab, width=25)
    work = Entry(lab, width=25)
    charge = Entry(lab, width=10)

    lname.grid(row=0, column=0, padx=5)
    work.grid(row=0, column=1, padx=5)
    charge.grid(row=0, column=2, padx=5)

    Button(lab, text="Add", bg="#2563eb", fg="white",
           command=lambda: add_labour()).grid(row=0, column=3, padx=10)

    lab_table = ttk.Treeview(main, columns=("Name","Work","Charge"),
                             show="headings", height=5)
    for c in lab_table["columns"]:
        lab_table.heading(c, text=c)
        lab_table.column(c, width=200, anchor="center")
    lab_table.pack(fill=X)

    # ================= EXTRA =================
    Label(main, text="Extra", font=("Segoe UI", 14, "bold"), bg="white").pack(anchor="w", pady=10)

    extra = Frame(main, bg="white")
    extra.pack(fill=X)

    ex_name = Entry(extra, width=25)
    ex_type = Entry(extra, width=25)
    ex_price = Entry(extra, width=10)

    ex_name.grid(row=0, column=0, padx=5)
    ex_type.grid(row=0, column=1, padx=5)
    ex_price.grid(row=0, column=2, padx=5)

    Button(extra, text="Add", bg="#2563eb", fg="white",
           command=lambda: add_extra()).grid(row=0, column=3, padx=10)

    extra_table = ttk.Treeview(main, columns=("Name","Type","Price"),
                               show="headings", height=4)
    for c in extra_table["columns"]:
        extra_table.heading(c, text=c)
        extra_table.column(c, width=200, anchor="center")
    extra_table.pack(fill=X)

    # ================= TOTAL =================
    total_var = StringVar(value="0")

    def calculate_total():
        total = (
            sum(m["total"] for m in materials) +
            sum(l["charge"] for l in labours) +
            sum(e["price"] for e in extras)
        )
        total_var.set(round(total, 2))

    Label(main, text="TOTAL ₹", font=("Segoe UI", 16, "bold"), bg="white").pack(pady=10)
    Label(main, textvariable=total_var,
          font=("Segoe UI", 22, "bold"),
          fg="green", bg="white").pack()

    # ================= FUNCTIONS =================
    def add_material():
        try:
            q = float(qty.get())
            r = float(rate.get())
            g = float(gst.get() or 0)

            base = convert_to_base(q, unit.get())
            amt = base * r
            total = round(amt + amt * g / 100, 2)

            materials.append({
                "name": mat_name.get(),
                "qty": base,
                "unit": unit.get(),
                "rate": r,
                "gst": g,
                "total": total
            })

            mat_table.insert("", END,
                values=(mat_name.get(), q, unit.get(), r, g, total))

            for e in (mat_name, qty, rate, gst):
                e.delete(0, END)

            calculate_total()
        except:
            messagebox.showerror("Error", "Invalid material data")

    def add_labour():
        try:
            c = float(charge.get())
            labours.append({
                "name": lname.get(),
                "work": work.get(),
                "charge": c
            })
            lab_table.insert("", END, values=(lname.get(), work.get(), c))
            lname.delete(0, END)
            work.delete(0, END)
            charge.delete(0, END)
            calculate_total()
        except:
            messagebox.showerror("Error", "Invalid labour")

    def add_extra():
        try:
            p = float(ex_price.get())
            extras.append({
                "name": ex_name.get(),
                "type": ex_type.get(),
                "price": p
            })
            extra_table.insert("", END, values=(ex_name.get(), ex_type.get(), p))
            ex_name.delete(0, END)
            ex_type.delete(0, END)
            ex_price.delete(0, END)
            calculate_total()
        except:
            messagebox.showerror("Error", "Invalid extra")

    # ================= SAVE =================
    # ================= SAVE =================
    def save_model():
        save_btn.config(state=DISABLED)
        con = None

        try:
            con = get_db()
            cur = con.cursor()

            # ---------- PRODUCT ----------
            cur.execute("INSERT OR IGNORE INTO products(name) VALUES (?)",
                        (product.get(),))
            cur.execute("SELECT id FROM products WHERE name=?",
                        (product.get(),))
            product_id = cur.fetchone()["id"]

            # ---------- MODEL ----------
            cur.execute("""
                INSERT INTO models
                (model_no, model_name, product_id,
                 cost_price, sell_price, image_path)
                VALUES (?,?,?,?,?,?)
            """, (
                model.get(),
                model.get(),
                product_id,
                float(total_var.get()),
                float(sell_price.get() or 0),
                image_path["path"]
            ))

            model_id = cur.lastrowid
            print("Model ID:", model_id)

            # ---------- MATERIALS ----------
            for m in materials:
                cur.execute("""
                    INSERT INTO model_materials
                    (model_id, material_name, quantity, unit,
                     rate, gst, total)
                    VALUES (?,?,?,?,?,?,?)
                """, (
                    model_id,
                    m["name"],
                    m["qty"],
                    m["unit"],
                    m["rate"],
                    m["gst"],
                    m["total"]
                ))

            # ---------- LABOUR ----------
            today = date.today().isoformat()
            for l in labours:
                cur.execute("""
                    INSERT INTO model_labour_log
                    (model_id, worker_name, model_no,
                     product_name, work, amount, date)
                    VALUES (?,?,?,?,?,?,?)
                """, (
                    model_id,
                    l["name"],
                    model.get(),
                    product.get(),
                    l["work"],
                    l["charge"],
                    today
                ))

            # ---------- EXTRAS ----------
            for e in extras:
                cur.execute("""
                    INSERT INTO model_extras
                    (model_id, title, extra_type, amount)
                    VALUES (?,?,?,?)
                """, (
                    model_id,
                    e["name"],
                    e["type"],
                    e["price"]
                ))

            # ==================================================
            # 🔥 COST SUMMARY (THIS FIXES ₹0 PROBLEM)
            # ==================================================
            material_total = sum(m["total"] for m in materials)
            labour_total   = sum(l["charge"] for l in labours)
            extra_total    = sum(e["price"] for e in extras)
            grand_total    = material_total + labour_total + extra_total

            cur.execute("""
                INSERT INTO model_cost_summary
                (model_id, material_total, labour_total, extra_total, grand_total)
                VALUES (?,?,?,?,?)
            """, (
                model_id,
                material_total,
                labour_total,
                extra_total,
                grand_total
            ))

            # ---------- COMMIT ----------
            con.commit()

            messagebox.showinfo("Success", "Model saved successfully!")
            if go_back:
                go_back()

        except Exception as e:
            if con:
                con.rollback()
            messagebox.showerror("Error", str(e))

        finally:
            if con:
                con.close()
            save_btn.config(state=NORMAL)

    save_btn = Button(main, text="SAVE", bg="#16a34a", fg="white",
                      font=("Segoe UI", 14, "bold"),
                      width=20, command=save_model)
    save_btn.pack(pady=25)
