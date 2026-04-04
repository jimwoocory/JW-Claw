
import sqlite3

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Clearing conversations ===")
try:
    cursor.execute("DELETE FROM conversations")
    deleted_count = cursor.rowcount
    print(f"Deleted {deleted_count} conversations")
    
    conn.commit()
    print("Committed changes")
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()

conn.close()
print("Done!")

