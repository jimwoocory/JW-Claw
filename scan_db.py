
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("Scanning database for error messages...\n")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

for table in tables:
    table_name = table[0]
    print(f"Checking table: {table_name}")
    
    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        for row in rows:
            for col in row:
                if col and isinstance(col, str):
                    if 'KERNEL_PANIC' in col or 'Docker Daemon' in col:
                        print(f"\n⚠️  FOUND ERROR IN TABLE {table_name}!")
                        print(f"Content snippet: {col[:500]}")
                        
                        if table_name == 'personas' and len(row) &gt; 2:
                            try:
                                data = json.loads(row[2])
                                if 'prompt' in data:
                                    print("\n--- Full prompt ---")
                                    print(data['prompt'][:1000])
                            except:
                                pass
    except Exception as e:
        print(f"Error scanning {table_name}: {e}")

conn.close()
print("\nScan complete.")

