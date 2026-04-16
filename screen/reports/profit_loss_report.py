from tkinter import *
from tkinter import ttk, messagebox
from database.db import get_db
import os

# ===== PDF =====
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def profit_loss_report_screen(root, go_back):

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
        text="💰 Profit & Loss Report",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        top,
        text="⬇ Download PDF",
        bg="#16a34a", fg="white",
        bd=0, padx=20, pady=8,
        command=lambda: download_pdf()
    ).pack(side=RIGHT, padx=10)

    Button(
        top,
        text="⬅ Back",
        command=go_back,
        bg="#e5e7eb",
        bd=0, padx=20, pady=8
    ).pack(side=RIGHT, padx=10)

    # -------- BODY --------
    body = Frame(root, bg="#f8fafc")
    body.pack(fill=BOTH, expand=True, padx=25, pady=25)

    cards = Frame(body, bg="#f8fafc")
    cards.pack(fill=X)

    def summary_card(title, color):
        card = Frame(cards, bg="white", height=120)
        card.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        card.pack_propagate(False)

        Label(card, text=title, bg="white",
              font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(15, 5))

        val = Label(card, text="₹0", bg="white",
                    fg=color, font=("Segoe UI", 22, "bold"))
        val.pack(anchor="w", padx=15)

        return val

    lbl_income = summary_card("Total Sales", "#2563eb")
    lbl_expense = summary_card("Worker Expense", "#dc2626")
    lbl_profit = summary_card("Net Profit", "#16a34a")

    # -------- TABLE --------
    table_frame = Frame(body, bg="#f8fafc")
    table_frame.pack(fill=BOTH, expand=True, pady=25)

    table = ttk.Treeview(
        table_frame,
        columns=("desc", "amount"),
        show="headings",
        height=8
    )

    table.heading("desc", text="DESCRIPTION")
    table.heading("amount", text="AMOUNT (₹)")

    table.column("desc", anchor="w", width=450)
    table.column("amount", anchor="center", width=200)

    table.pack(fill=BOTH, expand=True)

    report_data = []

    # -------- LOAD DATA --------
    def load_data():
        con = get_db()
        cur = con.cursor()

        # TOTAL SALES
        cur.execute("""
            SELECT IFNULL(SUM(quantity * sell_price), 0)
            FROM sales
        """)
        total_sales = cur.fetchone()[0]

        # TOTAL PROFIT (already net of production cost)
        cur.execute("""
            SELECT IFNULL(SUM(profit), 0)
            FROM sales
        """)
        net_profit = cur.fetchone()[0]

        # WORKER PAYMENTS (actual paid)
        cur.execute("""
            SELECT IFNULL(SUM(paid_amount), 0)
            FROM worker_payment
        """)
        worker_expense = cur.fetchone()[0]

        con.close()

        lbl_income.config(text=f"₹{total_sales:,.2f}")
        lbl_expense.config(text=f"₹{worker_expense:,.2f}")
        lbl_profit.config(text=f"₹{net_profit:,.2f}")

        table.delete(*table.get_children())
        report_data.clear()

        rows = [
            ("Total Sales", total_sales),
            ("Worker Expense (Paid)", worker_expense),
            ("Net Profit", net_profit),
        ]

        for r in rows:
            table.insert("", END, values=r)
            report_data.append(r)

    # -------- PDF --------
    def download_pdf():
        if not report_data:
            messagebox.showwarning("No Data", "No data available")
            return

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        pdf_dir = os.path.join(base_dir, "reports", "pdf")
        os.makedirs(pdf_dir, exist_ok=True)

        file_path = os.path.join(pdf_dir, "profit_loss_report.pdf")

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("<b>Profit & Loss Report</b>", styles["Title"]))
        elements.append(Paragraph(" ", styles["Normal"]))

        data = [["Description", "Amount (₹)"]]
        for r in report_data:
            data.append([r[0], f"{r[1]:,.2f}"])

        table_pdf = Table(data, colWidths=[300, 150])
        table_pdf.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ]))

        elements.append(table_pdf)
        doc.build(elements)

        messagebox.showinfo(
            "PDF Saved",
            f"Profit & Loss report saved at:\n{file_path}"
        )

    load_data()
