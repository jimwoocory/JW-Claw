
import sqlite3

print("=== 检查备份数据库原始数据 ===")
conn = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor = conn.cursor()

cursor.execute("SELECT * FROM conversations")
rows = cursor.fetchall()
print(f"Found {len(rows)} conversations")

for idx, row in enumerate(rows):
    conv_id = row[0]
    conv_data_raw = row[1]
    print(f"\n=== Conversation {idx} ID: {conv_id} ===")
    print(f"Data type: {type(conv_data_raw)}")
    if conv_data_raw:
        print(f"First 100 chars: {repr(conv_data_raw[:100])}")
        print(f"Length: {len(conv_data_raw)}")

conn.close()
