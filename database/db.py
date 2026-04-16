import sqlite3
import os
from contextlib import contextmanager

# ================= DB PATH =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tentmaker.db")

# ================= SAFE CONNECTION =================
def get_db():
    con = sqlite3.connect(DB_PATH, timeout=60)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

# ================= CONTEXT MANAGER =================
@contextmanager
def db_cursor():
    con = get_db()
    try:
        cur = con.cursor()
        yield con, cur
        con.commit()
    except Exception as e:
        con.rollback()
        print("DB ERROR:", e)
        raise
    finally:
        con.close()

# ================= INIT DATABASE =================
def init_db():
    with db_cursor() as (con, cur):

        # ---------- USERS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
        """)
        cur.execute("""
        INSERT OR IGNORE INTO users(username,password)
        VALUES ('admin','admin')
        """)

        # ---------- SUPPLIERS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS suppliers(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT,
            supplier_name TEXT UNIQUE,
            phone TEXT,
            address TEXT,
            opening_balance REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_DATE
        )
        """)

        # ---------- SUPPLIER LEDGER ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS supplier_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            entry_date TEXT,
            description TEXT,
            debit REAL DEFAULT 0,
            credit REAL DEFAULT 0,
            balance REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
        """)

        # ---------- RAW MATERIALS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS raw_materials(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            min_qty REAL DEFAULT 0,
            primary_unit TEXT DEFAULT 'meter',
            secondary_unit TEXT DEFAULT 'kg',
            conversion_ratio REAL DEFAULT 0,
            unit TEXT DEFAULT 'meter'
        )
        """)

        # ---------- RAW MATERIAL STOCK ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS raw_material_stock(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id INTEGER,
            supplier_id INTEGER,
            primary_qty REAL DEFAULT 0,
            secondary_qty REAL DEFAULT 0,
            UNIQUE(material_id, supplier_id),
            FOREIGN KEY(material_id) REFERENCES raw_materials(id),
            FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
        )
        """)

        # ---------- PRODUCTS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
        """)
        cur.execute("INSERT OR IGNORE INTO products(name) VALUES ('Tent')")

        # ---------- MODELS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS models(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_no TEXT UNIQUE,
            model_name TEXT,
            product_id INTEGER,
            cost_price REAL DEFAULT 0,
            sell_price REAL DEFAULT 0,
            image_path TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """)

        # ---------- PRODUCTION ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS production (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER,
            quantity REAL,
            date TEXT DEFAULT CURRENT_DATE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)

        # ---------- READYMADE STOCK ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS readymade_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER UNIQUE,
            quantity REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)

        # ---------- SALES ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            model_id INTEGER,
            quantity REAL DEFAULT 0,
            rate REAL DEFAULT 0,
            total REAL DEFAULT 0,
            source TEXT DEFAULT 'PRODUCTION',
            sale_date TEXT DEFAULT CURRENT_DATE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)

        # ---------- PRODUCTION STOCK ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS production_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER,
            model_name TEXT,
            product_name TEXT,
            quantity REAL DEFAULT 0,
            unit TEXT,
            date TEXT
        )
        """)

        # ---------- PRODUCTION COSTS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS production_costs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            production_id INTEGER,
            labour_cost REAL DEFAULT 0,
            extra_cost REAL DEFAULT 0,
            total_cost REAL DEFAULT 0,
            date TEXT,
            FOREIGN KEY(production_id) REFERENCES production(id)
        )
        """)

        # ---------- EXPENSES (🔥 PROPERLY INSIDE BLOCK) ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            amount REAL DEFAULT 0,
            date TEXT DEFAULT CURRENT_DATE,
            notes TEXT
        )
        """)
                # ---------- MODEL MATERIALS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS model_materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER,
            material_name TEXT,
            quantity REAL,
            unit TEXT,
            rate REAL,
            gst REAL,
            total REAL,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)

        # ---------- MODEL LABOUR MASTER ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS model_labour_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER,
            worker_name TEXT,
            model_no TEXT,
            product_name TEXT,
            work TEXT,
            amount REAL,
            date TEXT,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS raw_material_purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    qty REAL NOT NULL,
    rate REAL NOT NULL,
    total REAL NOT NULL,
    purchase_date TEXT NOT NULL,
    supplier TEXT,
    FOREIGN KEY(material_id) REFERENCES raw_materials(id)
)
        """)

        # ---------- MODEL EXTRAS ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS model_extras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER,
            title TEXT,
            extra_type TEXT,
            amount REAL,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)

        # ---------- MODEL COST SUMMARY (🔥 ZERO FIX) ----------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS model_cost_summary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id INTEGER UNIQUE,
            material_total REAL DEFAULT 0,
            labour_total REAL DEFAULT 0,
            extra_total REAL DEFAULT 0,
            grand_total REAL DEFAULT 0,
            FOREIGN KEY(model_id) REFERENCES models(id)
        )
        """)
        # ---------- PRODUCTION LABOUR (ACTUAL) ----------
        cur.execute("""
CREATE TABLE IF NOT EXISTS labour_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_name TEXT,
    production_id INTEGER,
    model_no TEXT,
    work TEXT,
    total_amount REAL,
    paid_now REAL,
    due_amount REAL,
    payment_date TEXT DEFAULT CURRENT_DATE,
    notes TEXT


)
""")
        cur.execute("""
CREATE TABLE IF NOT EXISTS worker_payment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id INTEGER,
    total_amount REAL DEFAULT 0,
    paid_amount REAL DEFAULT 0,
    status TEXT DEFAULT 'pending',
    payment_date DATE
)
""")



        print("✅ DATABASE READY (PRODUCTION + READY + SALES SOURCE FIXED)")


# ================= LIVE GODOWN STOCK UPSERT =================
def add_raw_material_stock(material_name, supplier_id, primary_qty, secondary_qty):
    with db_cursor() as (con, cur):

        cur.execute("INSERT OR IGNORE INTO raw_materials(name) VALUES (?)", (material_name,))
        cur.execute("SELECT id FROM raw_materials WHERE name=?", (material_name,))
        material_id = cur.fetchone()["id"]

        cur.execute("""
            INSERT INTO raw_material_stock
            (material_id, supplier_id, primary_qty, secondary_qty)
            VALUES (?,?,?,?)
            ON CONFLICT(material_id, supplier_id)
            DO UPDATE SET
                primary_qty   = primary_qty   + excluded.primary_qty,
                secondary_qty = secondary_qty + excluded.secondary_qty
        """, (material_id, supplier_id, primary_qty, secondary_qty))

# ================= ADD STOCK WITH EXTERNAL CURSOR =================
def add_raw_material_stock_with_cursor(cur, material_name, supplier_id, primary_qty, secondary_qty):

    cur.execute("INSERT OR IGNORE INTO raw_materials(name) VALUES (?)", (material_name,))
    cur.execute("SELECT id FROM raw_materials WHERE name=?", (material_name,))
    material_id = cur.fetchone()["id"]

    cur.execute("""
        INSERT INTO raw_material_stock
        (material_id, supplier_id, primary_qty, secondary_qty)
        VALUES (?,?,?,?)
        ON CONFLICT(material_id, supplier_id)
        DO UPDATE SET
            primary_qty   = primary_qty   + excluded.primary_qty,
            secondary_qty = secondary_qty + excluded.secondary_qty
    """, (material_id, supplier_id, primary_qty, secondary_qty))
