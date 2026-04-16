import sqlite3
import os

# === EXACT SAME DB AS APP ===
DB_PATH = os.path.join(os.path.dirname(__file__), "tent_manager.db")

con = sqlite3.connect(DB_PATH)
con.row_factory = sqlite3.Row
cur = con.cursor()

def add_column(table, column_def):
    try:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column_def}")
        print(f"✅ Added: {column_def} in {table}")
    except sqlite3.OperationalError as e:
        msg = str(e).lower()
        if "duplicate column" in msg:
            print(f"⚠️ Already exists: {column_def} in {table}")
        elif "no such table" in msg:
            print(f"❌ Table not found: {table}  (WRONG DB PATH!)")
        else:
            print(f"❌ Error on {table}.{column_def} -> {e}")

# ================= RAW MATERIALS =================
add_column("raw_materials", "primary_qty REAL DEFAULT 0")
add_column("raw_materials", "secondary_qty REAL DEFAULT 0")
add_column("raw_materials", "min_qty REAL DEFAULT 0")
add_column("raw_materials", "supplier_name TEXT")

# ================= SUPPLIERS =================
add_column("suppliers", "opening_balance REAL DEFAULT 0")

con.commit()
con.close()

print("🎉 MIGRATION COMPLETE — tent_manager.db UPDATED SAFELY")
