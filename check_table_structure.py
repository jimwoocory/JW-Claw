
import sqlite3

print("=== 当前数据库表结构 ===")
conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(conversations)")
print("Current DB:")
for col in cursor.fetchall():
    print(col)
conn.close()

print("\n=== 备份数据库表结构 ===")
conn = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(conversations)")
print("Backup DB:")
for col in cursor.fetchall():
    print(col)

print("\n=== 备份数据库完整数据 ===")
cursor.execute("SELECT * FROM conversations")
for row in cursor.fetchall():
    print(row)

conn.close()
