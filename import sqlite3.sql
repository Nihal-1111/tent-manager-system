import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "tent_manager.db")


# ================= CONNECTION (LOCK SAFE) =================
def get_db():
    con = sqlite3.connect(
        DB_PATH,
        timeout=30,
        check_same_thread=False
    )
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")   # 🔒 no lock
    con.execute("PRAGMA synchronous = NORMAL")
    return con


# ================= INIT DATABASE =================
def init_db():
    con = get_db()
    cur = con.cursor()

    # ================= USERS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)
    cur.execute("""
        INSERT OR IGNORE INTO users(username,password)
        VALUES ('admin','admin')
    """)

    # ================= SUPPLIERS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    """)

    # ================= RAW MATERIAL MASTER =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS raw_materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        quality TEXT,
        hsn TEXT,
        detail TEXT,
        primary_unit TEXT DEFAULT 'Kg',
        secondary_unit TEXT DEFAULT ''
    )
    """)

    # ================= RAW MATERIAL STOCK =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS raw_material_stock (
        material_id INTEGER PRIMARY KEY,
        primary_qty REAL DEFAULT 0,
        secondary_qty REAL DEFAULT 0,
        FOREIGN KEY(material_id)
            REFERENCES raw_materials(id)
            ON DELETE CASCADE
    )
    """)

    # ================= RAW MATERIAL PURCHASE =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS raw_material_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        bill_no TEXT,
        purchase_date TEXT,
        material_id INTEGER NOT NULL,
        primary_unit TEXT,
        primary_qty REAL DEFAULT 0,
        secondary_unit TEXT,
        secondary_qty REAL DEFAULT 0,
        fold REAL DEFAULT 1,
        net_qty REAL DEFAULT 0,
        rate REAL DEFAULT 0,
        amount REAL DEFAULT 0,
        FOREIGN KEY(material_id) REFERENCES raw_materials(id),
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
    )
    """)

    # ================= AUTO STOCK ADD =================
    cur.execute("""
    CREATE TRIGGER IF NOT EXISTS trg_purchase_stock
    AFTER INSERT ON raw_material_purchases
    BEGIN
        INSERT INTO raw_material_stock(material_id, primary_qty, secondary_qty)
        VALUES (NEW.material_id, NEW.primary_qty, NEW.secondary_qty)
        ON CONFLICT(material_id)
        DO UPDATE SET
            primary_qty = primary_qty + NEW.primary_qty,
            secondary_qty = secondary_qty + NEW.secondary_qty;
    END;
    """)

    # ================= PRODUCTS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    """)

    # ================= MODELS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS models (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_no TEXT UNIQUE NOT NULL,
        model_name TEXT DEFAULT '',
        product_id INTEGER NOT NULL,
        hsn_code TEXT,
        cost_price REAL DEFAULT 0,
        sell_price REAL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(product_id) REFERENCES products(id)
    )
    """)

    # ================= MODEL MATERIALS (BOM) =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS model_materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER NOT NULL,
        material_id INTEGER NOT NULL,
        primary_qty_per_unit REAL DEFAULT 0,
        secondary_qty_per_unit REAL DEFAULT 0,
        FOREIGN KEY(model_id) REFERENCES models(id) ON DELETE CASCADE,
        FOREIGN KEY(material_id) REFERENCES raw_materials(id),
        UNIQUE(model_id, material_id)
    )
    """)

    # ================= MODEL LABOUR =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS model_labours (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER NOT NULL,
        labour_name TEXT NOT NULL,
        labour_cost REAL NOT NULL,
        FOREIGN KEY(model_id) REFERENCES models(id) ON DELETE CASCADE
    )
    """)

    # ================= MODEL EXTRAS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS model_extras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER NOT NULL,
        extra_name TEXT NOT NULL,
        extra_cost REAL NOT NULL,
        FOREIGN KEY(model_id) REFERENCES models(id) ON DELETE CASCADE
    )
    """)

    # ================= PRODUCTION =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS production (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        production_date TEXT,
        FOREIGN KEY(model_id) REFERENCES models(id)
    )
    """)

    # ================= PRODUCTION MATERIAL CONSUME =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS production_material_consume (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        production_id INTEGER,
        material_id INTEGER,
        primary_qty REAL,
        secondary_qty REAL,
        FOREIGN KEY(production_id) REFERENCES production(id),
        FOREIGN KEY(material_id) REFERENCES raw_materials(id)
    )
    """)

    # ================= SALES =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER,
        quantity INTEGER,
        sell_price REAL,
        profit REAL,
        sale_date TEXT,
        FOREIGN KEY(model_id) REFERENCES models(id)
    )
    """)

    # ================= WORKERS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS workers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        mobile TEXT,
        daily_rate REAL NOT NULL
    )
    """)

    # ================= WORKER PAYMENT =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS worker_payment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id INTEGER,
        work_days INTEGER,
        total_amount REAL,
        paid_amount REAL DEFAULT 0,
        status TEXT DEFAULT 'pending',
        payment_date TEXT,
        FOREIGN KEY(worker_id) REFERENCES workers(id)
    )
    """)

    # ================= DEFAULT PRODUCTS =================
    cur.execute("INSERT OR IGNORE INTO products(name) VALUES ('Tent')")
    cur.execute("INSERT OR IGNORE INTO products(name) VALUES ('Furniture')")
    cur.execute("INSERT OR IGNORE INTO products(name) VALUES ('Decoration')")

    con.commit()
    con.close()

    print("✅ FINAL DATABASE READY — FLOW MATCHED & LOCK FREE")


# ⚠️ RUN ONLY ONCE
# init_db()
