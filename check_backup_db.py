
import sqlite3
import json
from datetime import datetime

print("=== 检查备份数据库 ===")
conn = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables:", tables)

for table in tables:
    table_name = table[0]
    if table_name == 'conversations':
        print(f"\n--- {table_name} ---")
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        print(f"Found {len(rows)} conversations")
        
        for row in rows:
            conv_id = row[0]
            conv_data_raw = row[1]
            print(f"\n=== Conversation ID: {conv_id} ===")
            
            if conv_data_raw:
                try:
                    conv_data = json.loads(conv_data_raw)
                    if isinstance(conv_data, dict) and 'messages' in conv_data:
                        print(f"Number of messages: {len(conv_data['messages'])}")
                except Exception as e:
                    print(f"Error: {e}")

conn.close()
