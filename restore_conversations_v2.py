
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

print(f"\n=== 从备份读取 conversations ===")
cursor_backup.execute("SELECT * FROM conversations")
backup_convs = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_convs)} 个对话")

cursor_current.execute("SELECT * FROM conversations")
current_convs = cursor_current.fetchall()
current_conv_ids = set(conv[0] for conv in current_convs)
print(f"[INFO] 当前数据库中有 {len(current_convs)} 个对话")

restored_count = 0
for conv in backup_convs:
    conv_id = conv[0]
    if conv_id not in current_conv_ids:
        placeholders = ', '.join(['?' for _ in conv])
        cursor_current.execute(f"INSERT INTO conversations VALUES ({placeholders})", conv)
        print(f"[OK] 恢复对话: {conv_id}")
        restored_count += 1
    else:
        print(f"[SKIP] 对话已存在: {conv_id}")

print(f"\n=== 恢复 platform_sessions ===")
cursor_backup.execute("SELECT * FROM platform_sessions")
backup_sessions = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_sessions)} 个会话")

cursor_current.execute("SELECT * FROM platform_sessions")
current_sessions = cursor_current.fetchall()
current_session_ids = set(sess[0] for sess in current_sessions)

for sess in backup_sessions:
    sess_id = sess[0]
    if sess_id not in current_session_ids:
        placeholders = ', '.join(['?' for _ in sess])
        cursor_current.execute(f"INSERT INTO platform_sessions VALUES ({placeholders})", sess)
        print(f"[OK] 恢复会话: {sess_id}")

print(f"\n=== 恢复 platform_message_history ===")
cursor_backup.execute("SELECT * FROM platform_message_history")
backup_messages = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_messages)} 条消息")

cursor_current.execute("SELECT * FROM platform_message_history")
current_messages = cursor_current.fetchall()
current_msg_ids = set(msg[0] for msg in current_messages)

for msg in backup_messages:
    msg_id = msg[0]
    if msg_id not in current_msg_ids:
        placeholders = ', '.join(['?' for _ in msg])
        cursor_current.execute(f"INSERT INTO platform_message_history VALUES ({placeholders})", msg)

print(f"\n=== 恢复 personas ===")
cursor_backup.execute("SELECT * FROM personas")
backup_personas = cursor_backup.fetchall()
print(f"[INFO] 备份中有 {len(backup_personas)} 个人格")

cursor_current.execute("SELECT * FROM personas")
current_personas = cursor_current.fetchall()
current_persona_ids = set(p[0] for p in current_personas)

for persona in backup_personas:
    persona_id = persona[0]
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
