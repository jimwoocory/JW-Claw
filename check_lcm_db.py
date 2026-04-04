
import sqlite3
import json
from pathlib import Path

# 连接到 LCM 数据库
db_path = Path.home() / ".openclaw" / "lcm.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== LCM 数据库表结构 ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for table in tables:
    print(f"\n表名: {table[0]}")
    cursor.execute(f"PRAGMA table_info({table[0]});")
    columns = cursor.fetchall()
    print("列:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")

print("\n\n=== conversations 表内容 ===")
try:
    cursor.execute("SELECT * FROM conversations;")
    rows = cursor.fetchall()
    print(f"共有 {len(rows)} 条记录")
    for row in rows:
        print(row)
except Exception as e:
    print(f"查询失败: {e}")

print("\n\n=== 会话文件列表 ===")
sessions_dir = Path.home() / ".openclaw" / "agents" / "main" / "sessions"
if sessions_dir.exists():
    jsonl_files = list(sessions_dir.glob("*.jsonl"))
    print(f"找到 {len(jsonl_files)} 个会话文件:")
    for f in jsonl_files:
        print(f"  - {f.name}")

conn.close()
