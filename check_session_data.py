
import sqlite3
from pathlib import Path

# 连接到 LCM 数据库
db_path = Path.home() / ".openclaw" / "lcm.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 检查已追踪的会话详情 ===")

# 获取所有 conversation
cursor.execute("SELECT conversation_id, session_id, title FROM conversations;")
conversations = cursor.fetchall()

for conv in conversations:
    conv_id, session_id, title = conv
    print(f"\n会话 ID: {session_id} (conversation_id={conv_id})")
    
    # 检查消息数量
    cursor.execute("SELECT COUNT(*) FROM messages WHERE conversation_id = ?;", (conv_id,))
    msg_count = cursor.fetchone()[0]
    print(f"  消息数: {msg_count}")
    
    # 检查摘要数量
    cursor.execute("SELECT COUNT(*) FROM summaries WHERE conversation_id = ?;", (conv_id,))
    sum_count = cursor.fetchone()[0]
    print(f"  摘要数: {sum_count}")
    
    # 检查上下文项数量
    cursor.execute("SELECT COUNT(*) FROM context_items WHERE conversation_id = ?;", (conv_id,))
    ctx_count = cursor.fetchone()[0]
    print(f"  上下文项数: {ctx_count}")

conn.close()

print("\n\n=== 总结 ===")
print("问题原因:")
print("- LCM 数据库中只有 2 个会话被追踪")
print("- 但有 7 个会话文件存在")
print("- 没有被追踪的会话在 TUI 中无法查看详情")
print("\n解决方案:")
print("- 使用 OpenClaw 继续与那些会话交互，它们会被自动添加到 LCM 数据库")
print("- 或者使用 lcm-tui 的 backfill 功能导入历史会话")
