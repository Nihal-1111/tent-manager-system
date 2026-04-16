from tkinter import *
from tkinter import ttk
from datetime import date

from screen.reports.sales_report import sales_report_screen
from screen.reports.production_reports import production_report_screen
from screen.reports.inventory_report import inventory_report_screen
from screen.reports.worker_report import worker_report_screen
from screen.reports.profit_loss_report import profit_loss_report_screen
from screen.reports.supplier_material_report import supplier_material_report_screen


def reports_menu_screen(root, go_dashboard):

    # -------- CLEAR --------
    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f8fafc")

    # ================= HEADER =================
    header = Frame(root, bg="white", height=70)
    header.pack(fill=X)
    header.pack_propagate(False)

    Label(
        header, text="Reports",
        font=("Segoe UI", 20, "bold"),
        bg="white"
    ).pack(side=LEFT, padx=25)

    Button(
        header, text="⬅ Back",
        command=go_dashboard,
        bg="#e5e7eb", bd=0,
        padx=18, pady=8
    ).pack(side=RIGHT, padx=25)

    # ================= DATE FILTER =================
    filter_card = Frame(root, bg="white", padx=25, pady=20)
    filter_card.pack(fill=X, padx=25, pady=20)

    Label(
        filter_card, text="📅 Select Report Period",
        font=("Segoe UI", 14, "bold"),
        bg="white"
    ).grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 10))

    Label(filter_card, text="From Date", bg="white").grid(row=1, column=0, sticky="w")
    Label(filter_card, text="To Date", bg="white").grid(row=1, column=2, sticky="w")

    from_date = StringVar(value="01-Jan-2024")
    to_date = StringVar(value="10-Jan-2024")

    Entry(filter_card, textvariable=from_date, width=18).grid(row=2, column=0, padx=5)
    Entry(filter_card, textvariable=to_date, width=18).grid(row=2, column=2, padx=5)

    Button(
        filter_card, text="This Month",
        bg="#e5e7eb", bd=0,
        padx=20, pady=8
    ).grid(row=2, column=4, padx=10)

    Button(
        filter_card, text="Last Month",
        bg="#e5e7eb", bd=0,
        padx=20, pady=8
    ).grid(row=2, column=5)

    # ================= REPORT CARDS =================
    body = Frame(root, bg="#f8fafc")
    body.pack(fill=BOTH, expand=True, padx=25, pady=10)

    def report_card(title, desc, command):
        card = Frame(
            body, bg="white",
            height=110,
            highlightbackground="#e5e7eb",
            highlightthickness=1
        )
        card.pack(fill=X, pady=10)
        card.pack_propagate(False)

        Button(
            card,
            text=f"{title}\n{desc}",
            font=("Segoe UI", 13),
            justify=LEFT,
            anchor="w",
            bd=0,
            bg="white",
            command=command
        ).pack(fill=BOTH, expand=True, padx=20)

    report_card(
        "🏭 Production Report",
        "Daily / Monthly production summary",
        lambda: production_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )

    report_card(
        "📈 Sales Report",
        "Sales analysis with profit",
        lambda: sales_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )

    report_card(
        "📦 Inventory Report",
        "Current stock & raw material",
        lambda: inventory_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )

    report_card(
        "👷 Worker Report",
        "Worker payments & activity",
        lambda: worker_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )

    report_card(
        "💰 Profit & Loss",
        "Overall income vs expense",
        lambda: profit_loss_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )

    report_card(
        "🚚 Supplier Material Report",
        "Supplier-wise purchases",
        lambda: supplier_material_report_screen(
            root,
            lambda: reports_menu_screen(root, go_dashboard)
        )
    )
