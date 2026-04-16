from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
import os
from datetime import date

# ===== PDF LIB =====
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def sales_report_screen(root, go_back):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ===== HEADER =====
    top = Frame(root, bg="white", height=70)
    top.pack(fill=X)
    top.pack_propagate(False)

    Label(
        top, text="📈 Sales Report",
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
        bg="#16a34a", fg="white",
        bd=0, padx=20, pady=8,
        command=lambda: download_pdf()
    ).pack(side=RIGHT, padx=10)

    # ===== TABLE =====
    frame = Frame(root, bg="#f8fafc")
    frame.pack(fill=BOTH, expand=True, padx=25, pady=20)

    cols = ("date", "model", "qty", "amount", "profit")
    table = ttk.Treeview(frame, columns=cols, show="headings")

    for c in cols:
        table.heading(c, text=c.upper())
        table.column(c, anchor="center")

    table.pack(fill=BOTH, expand=True)

    # ===== LOAD DATA =====
    def load_data():
        table.delete(*table.get_children())
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT s.sale_date, m.model_no, s.quantity, s.sell_price, s.profit
            FROM sales s
            LEFT JOIN models m ON s.model_id = m.id
            ORDER BY s.sale_date DESC
        """)

        for row in cur.fetchall():
            table.insert("", END, values=row)

        con.close()

    # ===== PDF DOWNLOAD =====
    def download_pdf():
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT s.sale_date, m.model_no, s.quantity, s.sell_price, s.profit
            FROM sales s
            LEFT JOIN models m ON s.model_id = m.id
            ORDER BY s.sale_date DESC
        """)

        rows = cur.fetchall()
        con.close()

        if not rows:
            messagebox.showwarning("No Data", "No sales data found!")
            return

        # Folder
        pdf_dir = os.path.join("reports", "pdf")
        os.makedirs(pdf_dir, exist_ok=True)

        file_path = os.path.join(
            pdf_dir,
            f"sales_report_{date.today()}.pdf"
        )

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()

        elements = []
        elements.append(Paragraph("Sales Report", styles["Title"]))
        elements.append(Paragraph(f"Date: {date.today()}", styles["Normal"]))
        elements.append(Paragraph(" ", styles["Normal"]))

        data = [
            ["Date", "Model", "Qty", "Amount", "Profit"]
        ]

        total_profit = 0

        for r in rows:
            data.append(list(r))
            total_profit += r[4] if r[4] else 0

        data.append(["", "", "", "Total Profit", total_profit])

        table_pdf = Table(data, repeatRows=1)
        table_pdf.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold")
        ]))

        elements.append(table_pdf)
        doc.build(elements)

        messagebox.showinfo(
            "PDF Saved",
            f"Sales report saved successfully!\n\nLocation:\n{file_path}"
        )

    load_data()
