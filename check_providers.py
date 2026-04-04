
import sqlite3
import json

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Checking providers table ===")
try:
    cursor.execute("SELECT * FROM providers")
    rows = cursor.fetchall()
    print(f"Found {len(rows)} providers")
    for row in rows:
        print(f"\nProvider ID: {row[0]}")
        print(f"Provider Type: {row[1]}")
        print(f"Provider Name: {row[2]}")
        print(f"Model: {row[3]}")
        print(f"Config (truncated): {str(row[4])[:200]}...")
except Exception as e:
    print(f"Error: {e}")

conn.close()

