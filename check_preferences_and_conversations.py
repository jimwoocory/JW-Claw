
import sqlite3
import json

print("=== 检查备份数据库中的 preferences ===")
conn_backup = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor_backup = conn_backup.cursor()
cursor_backup.execute("SELECT * FROM preferences")
preferences = cursor_backup.fetchall()
for p in preferences:
    print("Key: %s, Value: %s" % (p[5], p[6]))

print("\n=== 检查备份数据库中的 conversations ===")
cursor_backup.execute("SELECT * FROM conversations")
conversations = cursor_backup.fetchall()
for conv in conversations:
    print("\nConversation ID: %s" % conv[2])
    print("Title: %s" % conv[7])
    if conv[6]:
        print("Content length: %d" % len(conv[6]))
        try:
            content = json.loads(conv[6])
            if isinstance(content, dict) and 'messages' in content:
                print("Messages count: %d" % len(content['messages']))
        except:
            pass

conn_backup.close()

print("\n=== 检查当前数据库中的 preferences ===")
conn_current = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor_current = conn_current.cursor()
cursor_current.execute("SELECT * FROM preferences")
preferences = cursor_current.fetchall()
for p in preferences:
    print("Key: %s, Value: %s" % (p[5], p[6]))

conn_current.close()
