from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
import os

# ===== PDF =====
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def inventory_report_screen(root, go_back):

    # ---------- CLEAR ----------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ================= HEADER =================
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top, text="📦 Inventory Report",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        top, text="⬅ Back",
        command=go_back,
        bg="#e5e7eb", bd=0,
        padx=20, pady=8
    ).pack(side=RIGHT, padx=10)

    Button(
        top, text="⬇ Download PDF",
        command=lambda: download_pdf(),
        bg="#16a34a", fg="white",
        bd=0, padx=20, pady=8
    ).pack(side=RIGHT, padx=10)

    # ================= TABLE =================
    frame = Frame(root, bg="#f8fafc")
    frame.pack(fill=BOTH, expand=True, padx=25, pady=20)

    cols = ("Material", "Quantity", "Unit")
    table = ttk.Treeview(frame, columns=cols, show="headings")

    for c in cols:
        table.heading(c, text=c.upper())
        table.column(c, anchor="center")

    table.pack(fill=BOTH, expand=True)

    inventory_data = []

    # ================= LOAD DATA (✅ FIXED QUERY) =================
    def load_data():
        table.delete(*table.get_children())
        inventory_data.clear()

        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                rm.name,
                rs.primary_qty,
                rm.unit
            FROM raw_material_stock rs
            JOIN raw_materials rm ON rm.id = rs.material_id
            ORDER BY rm.name
        """)

        rows = cur.fetchall()
        con.close()

        for r in rows:
            table.insert("", END, values=r)
            inventory_data.append(r)

    # ================= PDF =================
    def download_pdf():
        if not inventory_data:
            messagebox.showwarning("No Data", "No inventory data found")
            return

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        pdf_dir = os.path.join(base_dir, "reports", "pdf")
        os.makedirs(pdf_dir, exist_ok=True)

        file_path = os.path.join(pdf_dir, "inventory_report.pdf")

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("Inventory Report", styles["Title"]))
        elements.append(Paragraph(" ", styles["Normal"]))

        data = [["Material", "Quantity", "Unit"]]
        for row in inventory_data:
            data.append(list(row))

        table_pdf = Table(data, colWidths=[220, 100, 100])
        table_pdf.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]))

        elements.append(table_pdf)
        doc.build(elements)

        messagebox.showinfo(
            "PDF Saved",
            f"Inventory report saved successfully!\n\n{file_path}"
        )

    load_data()
