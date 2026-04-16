from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
import os

# ===== PDF =====
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def worker_report_screen(root, go_back):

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
        text="👷 Worker Payment Report",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        top,
        text="⬇ Download PDF",
        command=lambda: download_pdf(),
        bg="#16a34a",
        fg="white",
        bd=0,
        padx=20,
        pady=8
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

    columns = ("worker", "total_work", "total_paid", "pending")

    table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=15
    )

    table.heading("worker", text="WORKER NAME")
    table.heading("total_work", text="TOTAL WORK AMOUNT")
    table.heading("total_paid", text="PAID AMOUNT")
    table.heading("pending", text="PENDING AMOUNT")

    table.column("worker", anchor="w", width=250)
    table.column("total_work", anchor="center", width=180)
    table.column("total_paid", anchor="center", width=180)
    table.column("pending", anchor="center", width=180)

    table.pack(fill=BOTH, expand=True)

    worker_data = []

    # -------- LOAD DATA (✅ FIXED) --------
    def load_data():
        con = get_db()
        cur = con.cursor()

        cur.execute("""
            SELECT
                w.name,
                IFNULL(SUM(a.working_days * w.daily_rate), 0) AS total_work,
                IFNULL(SUM(p.amount), 0) AS total_paid,
                IFNULL(SUM(a.working_days * w.daily_rate), 0)
                  - IFNULL(SUM(p.amount), 0) AS pending
            FROM workers w
            LEFT JOIN worker_attendance a ON w.id = a.worker_id
            LEFT JOIN worker_paid p ON w.id = p.worker_id
            GROUP BY w.id
            ORDER BY w.name
        """)

        rows = cur.fetchall()
        table.delete(*table.get_children())
        worker_data.clear()

        for r in rows:
            table.insert("", END, values=r)
            worker_data.append(r)

        con.close()

    # -------- PDF --------
    def download_pdf():
        if not worker_data:
            messagebox.showwarning("No Data", "No worker data available")
            return

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        pdf_dir = os.path.join(base_dir, "reports", "pdf")
        os.makedirs(pdf_dir, exist_ok=True)

        file_path = os.path.join(pdf_dir, "worker_report.pdf")

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("Worker Payment Report", styles["Title"]))
        elements.append(Paragraph(" ", styles["Normal"]))

        data = [["Worker", "Total Work", "Paid", "Pending"]]
        for r in worker_data:
            data.append(list(r))

        table_pdf = Table(data, colWidths=[170, 120, 120, 120])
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
            f"Worker report saved successfully!\n\n{file_path}"
        )

    load_data()
