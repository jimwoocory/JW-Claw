
import sqlite3

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Checking table structures ===")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

for table in tables:
    table_name = table[0]
    print("\n--- Table: %s ---" % table_name)
    cursor.execute("PRAGMA table_info(%s)" % table_name)
    cols = cursor.fetchall()
    for col in cols:
        print("  %s (%s)" % (col[1], col[2]))

conn.close()

