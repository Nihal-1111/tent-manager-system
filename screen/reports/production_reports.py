from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
import os

# ===== PDF =====
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def production_report_screen(root, go_back):

    # -------- CLEAR --------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # -------- TOP BAR --------
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top,
        text="🏭 Production Report",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        top,
        text="⬇ Download PDF",
        bg="#16a34a",
        fg="white",
        bd=0,
        padx=20,
        pady=8,
        command=lambda: download_pdf()
    ).pack(side=RIGHT, padx=10)

    Button(
        top,
        text="⬅ Back",
        command=go_back,
        bg="#e5e7eb",
        bd=0,
        padx=20,
        pady=8
    ).pack(side=RIGHT, padx=10)

    # -------- TABLE --------
    frame = Frame(root, bg="#f8fafc")
    frame.pack(fill=BOTH, expand=True, padx=25, pady=20)

    columns = ("model", "qty", "date")
    table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=15
    )

    table.heading("model", text="MODEL NO")
    table.heading("qty", text="QUANTITY")
    table.heading("date", text="PRODUCTION DATE")

    table.column("model", anchor="center", width=220)
    table.column("qty", anchor="center", width=150)
    table.column("date", anchor="center", width=200)

    table.pack(fill=BOTH, expand=True)

    report_data = []

    # -------- LOAD DATA --------
    def load_data():
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                m.model_no,
                p.quantity,
                p.production_date
            FROM production p
            LEFT JOIN models m ON p.model_id = m.id
            ORDER BY p.production_date DESC
        """)

        rows = cur.fetchall()

        table.delete(*table.get_children())
        report_data.clear()

        for r in rows:
            table.insert("", END, values=r)
            report_data.append(r)

        con.close()

    # -------- PDF --------
    def download_pdf():
        if not report_data:
            messagebox.showwarning("No Data", "No production data found")
            return

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        pdf_dir = os.path.join(base_dir, "reports", "pdf")
        os.makedirs(pdf_dir, exist_ok=True)

        file_path = os.path.join(pdf_dir, "production_report.pdf")

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("<b>Production Report</b>", styles["Title"]))
        elements.append(Paragraph(" ", styles["Normal"]))

        data = [["Model No", "Quantity", "Production Date"]]

        total_qty = 0
        for r in report_data:
            data.append([r[0], r[1], r[2]])
            total_qty += r[1]

        data.append(["", f"Total: {total_qty}", ""])

        table_pdf = Table(data, colWidths=[180, 120, 160])
        table_pdf.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ]))

        elements.append(table_pdf)
        doc.build(elements)

        messagebox.showinfo(
            "PDF Saved",
            f"Production report saved at:\n{file_path}"
        )

    load_data()
