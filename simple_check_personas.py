
import sqlite3

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Checking personas table structure ===")
cursor.execute("PRAGMA table_info(personas)")
for col in cursor.fetchall():
    print(col)

print("\n=== All personas ===")
cursor.execute("SELECT * FROM personas")
rows = cursor.fetchall()
for i, row in enumerate(rows):
    print(f"\nPersona {i}:")
    for j, val in enumerate(row):
        print(f"  Column {j}: {type(val)} - {val}")
        if isinstance(val, str) and len(val) &gt; 200:
            print(f"  Preview: {val[:200]}...")

conn.close()

