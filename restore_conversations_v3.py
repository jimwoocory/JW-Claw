
import sqlite3
import shutil
from datetime import datetime

BACKUP_DB = '/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db'
CURRENT_DB = '/Users/dianchi/Openclaw/data/data_v4.db'

print(f"[INFO] 开始恢复聊天记录...")
print(f"[INFO] 备份数据库: {BACKUP_DB}")
print(f"[INFO] 当前数据库: {CURRENT_DB}")

shutil.copy2(CURRENT_DB, CURRENT_DB + '.backup_before_restore_' + datetime.now().strftime('%Y%m%d_%H%M%S'))
print(f"[OK] 已备份当前数据库")

conn_backup = sqlite3.connect(BACKUP_DB)
conn_current = sqlite3.connect(CURRENT_DB)
cursor_backup = conn_backup.cursor()
cursor_current = conn_current.cursor()

print(f"\n=== 获取表结构 ===")

cursor_backup.execute("PRAGMA table_info(conversations)")
backup_cols = [col[1] for col in cursor_backup.fetchall()]
print(f"[INFO] 备份 conversations 列: {backup_cols}")

cursor_current.execute("PRAGMA table_info(conversations)")
current_cols = [col[1] for col in cursor_current.fetchall()]
print(f"[INFO] 当前 conversations 列: {current_cols}")

inner_conv_idx = backup_cols.index('inner_conversation_id')
print(f"[INFO] inner_conversation_id 列索引: {inner_conv_idx}")

print(f"\n=== 从备份读取 conversations ===")
cursor_backup.execute("SELECT * FROM conversations")
backup_convs = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_convs)} 个对话")

cursor_current.execute("SELECT inner_conversation_id FROM conversations")
current_inner_ids = set(row[0] for row in cursor_current.fetchall())
print(f"[INFO] 当前数据库中有 {len(current_inner_ids)} 个对话")

restored_count = 0
for conv in backup_convs:
    inner_id = conv[inner_conv_idx]
    if inner_id not in current_inner_ids:
        placeholders = ', '.join(['?' for _ in conv])
        cursor_current.execute(f"INSERT INTO conversations VALUES ({placeholders})", conv)
        print(f"[OK] 恢复对话: {inner_id}")
        restored_count += 1
    else:
        print(f"[SKIP] 对话已存在: {inner_id}")

print(f"\n=== 恢复 platform_sessions ===")
cursor_backup.execute("SELECT * FROM platform_sessions")
backup_sessions = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_sessions)} 个会话")

cursor_backup.execute("PRAGMA table_info(platform_sessions)")
sess_cols = [col[1] for col in cursor_backup.fetchall()]
sess_id_idx = sess_cols.index('id')

cursor_current.execute("SELECT id FROM platform_sessions")
current_session_ids = set(row[0] for row in cursor_current.fetchall())

for sess in backup_sessions:
    sess_id = sess[sess_id_idx]
    if sess_id not in current_session_ids:
        placeholders = ', '.join(['?' for _ in sess])
        cursor_current.execute(f"INSERT INTO platform_sessions VALUES ({placeholders})", sess)
        print(f"[OK] 恢复会话: {sess_id}")

print(f"\n=== 恢复 platform_message_history ===")
cursor_backup.execute("SELECT * FROM platform_message_history")
backup_messages = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_messages)} 条消息")

cursor_backup.execute("PRAGMA table_info(platform_message_history)")
msg_cols = [col[1] for col in cursor_backup.fetchall()]
msg_id_idx = msg_cols.index('id')

cursor_current.execute("SELECT id FROM platform_message_history")
current_msg_ids = set(row[0] for row in cursor_current.fetchall())

for msg in backup_messages:
    msg_id = msg[msg_id_idx]
    if msg_id not in current_msg_ids:
        placeholders = ', '.join(['?' for _ in msg])
        cursor_current.execute(f"INSERT INTO platform_message_history VALUES ({placeholders})", msg)

print(f"\n=== 恢复 personas ===")
cursor_backup.execute("SELECT * FROM personas")
backup_personas = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_personas)} 个人格")

cursor_backup.execute("PRAGMA table_info(personas)")
persona_cols = [col[1] for col in cursor_backup.fetchall()]
persona_id_idx = persona_cols.index('id')

cursor_current.execute("SELECT id FROM personas")
current_persona_ids = set(row[0] for row in cursor_current.fetchall())

for persona in backup_personas:
    persona_id = persona[persona_id_idx]
    if persona_id not in current_persona_ids:
        placeholders = ', '.join(['?' for _ in persona])
        cursor_current.execute(f"INSERT INTO personas VALUES ({placeholders})", persona)

conn_current.commit()
conn_backup.close()
conn_current.close()

print(f"\n{'='*50}")
print(f"[SUCCESS] 恢复完成!")
print(f"  - 恢复对话数: {restored_count}")
print(f"{'='*50}")
