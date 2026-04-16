import sqlite3

con = sqlite3.connect("tent_manager.db")
cur = con.cursor()

# add supplier_name
try:
    cur.execute("ALTER TABLE raw_materials ADD COLUMN supplier_name TEXT")
    print("✅ supplier_name column added")
except Exception as e:
    print("ℹ supplier_name already exists")

# add parcel_no
try:
    cur.execute("ALTER TABLE raw_materials ADD COLUMN parcel_no TEXT")
    print("✅ parcel_no column added")
except Exception as e:
    print("ℹ parcel_no already exists")

con.commit()
con.close()
print("🎉 Database updated successfully")
