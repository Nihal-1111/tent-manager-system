from tkinter import *
from tkinter import messagebox
from database.db import get_db


def add_worker_screen(root, go_back):

    for w in root.winfo_children():
        w.destroy()

    root.configure(bg="#f1f5f9")

    card = Frame(root, bg="white", padx=30, pady=25)
    card.place(relx=0.5, rely=0.5, anchor="center")

    Label(card, text="ADD WORKER",
          font=("Segoe UI", 20, "bold"),
          bg="white").grid(row=0, column=0, columnspan=2, pady=15)

    def field(text, r):
        Label(card, text=text, bg="white").grid(row=r, column=0, sticky="e", padx=10)
        e = Entry(card, width=25)
        e.grid(row=r, column=1, pady=6)
        return e

    name_entry = field("Name", 1)
    phone_entry = field("Phone", 2)
    work_entry = field("Work", 3)
    charge_entry = field("Charge", 4)

    def save_worker():
        try:
            if not name_entry.get():
                messagebox.showerror("Error", "Name is required")
                return

            con = get_db()
            cur = con.cursor()

            cur.execute("""
                INSERT INTO workers (name, phone, work, charge)
                VALUES (?, ?, ?, ?)
            """, (
                name_entry.get(),
                phone_entry.get(),
                work_entry.get(),
                float(charge_entry.get() or 0)
            ))

            con.commit()
            con.close()

            messagebox.showinfo("Saved", "Worker added successfully")

            go_back()   # 🔗 Always return to previous screen

        except Exception as e:
            messagebox.showerror("Error", str(e))

    Button(card, text="SAVE WORKER",
           bg="#2563eb", fg="white",
           font=("Segoe UI", 12, "bold"),
           width=20,
           command=save_worker)\
        .grid(row=6, column=0, columnspan=2, pady=20)

    Button(card, text="← Back",
           command=go_back)\
        .grid(row=7, column=0, columnspan=2)
