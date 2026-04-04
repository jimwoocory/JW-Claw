
import shutil
from datetime import datetime

BACKUP_DB = '/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db'
CURRENT_DB = '/Users/dianchi/Openclaw/data/data_v4.db'

print(f"[INFO] 使用备份数据库替换当前数据库...")
print(f"[INFO] 备份数据库: {BACKUP_DB}")
print(f"[INFO] 当前数据库: {CURRENT_DB}")

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
current_backup = CURRENT_DB + '.backup_before_replace_' + timestamp
shutil.copy2(CURRENT_DB, current_backup)
print(f"[OK] 已将当前数据库备份到: {current_backup}")

shutil.copy2(BACKUP_DB, CURRENT_DB)
shutil.copy2(BACKUP_DB + '-shm', CURRENT_DB + '-shm')
shutil.copy2(BACKUP_DB + '-wal', CURRENT_DB + '-wal')
print(f"[OK] 已用备份数据库替换当前数据库")

print(f"\n{'='*50}")
print(f"[SUCCESS] 恢复完成!")
print(f"  - 当前数据库已替换为 3月29日 的备份")
print(f"  - 原数据库已备份为: {current_backup}")
print(f"{'='*50}")
