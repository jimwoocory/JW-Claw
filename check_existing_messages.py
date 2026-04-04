
import sqlite3
from pathlib import Path

# 连接到 LCM 数据库
db_path = Path.home() / ".openclaw" / "lcm.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取已有的第一条消息
print("=== 查看已导入消息的结构 ===")
cursor.execute("SELECT * FROM messages WHERE conversation_id = 1 LIMIT 3;")
rows = cursor.fetchall()

for row in rows:
    print(f"\n消息 ID: {row[0]}")
    print(f"Role: {row[3]}")
    print(f"Content (前 200 字符): {row[4][:200]}...")

conn.close()
