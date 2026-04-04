
import sqlite3
import json

print("=== 备份数据库中的 personas ===")
conn_backup = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor_backup = conn_backup.cursor()
cursor_backup.execute("SELECT * FROM personas")
backup_personas = cursor_backup.fetchall()
print("备份中有 %d 个人格：" % len(backup_personas))
for p in backup_personas:
    print("  ID: %s, Name: %s" % (p[2], p[3]))

print("\n=== 当前数据库中的 personas ===")
conn_current = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor_current = conn_current.cursor()
cursor_current.execute("SELECT * FROM personas")
current_personas = cursor_current.fetchall()
print("当前有 %d 个人格：" % len(current_personas))
for p in current_personas:
    print("  ID: %s, Name: %s" % (p[2], p[3]))

print("\n=== 检查 dianchi.maintain 相关 ===")
cursor_backup.execute("SELECT * FROM personas WHERE name LIKE ? OR name LIKE ?", ('%dianchi%', '%maintain%'))
dianchi_backup = cursor_backup.fetchall()
print("备份中找到 %d 个匹配：" % len(dianchi_backup))
for p in dianchi_backup:
    print("  ID: %s, Name: %s" % (p[2], p[3]))
    if p[5]:
        preview = p[5][:200] if len(p[5]) &gt; 200 else p[5]
        print("  内容预览: %s" % preview)

conn_backup.close()
conn_current.close()
