
import shutil
from datetime import datetime

BACKUP_CONFIG = '/Users/dianchi/Openclaw/data.backup.20260329_165710/cmd_config.json'
CURRENT_CONFIG = '/Users/dianchi/Openclaw/data/cmd_config.json'

print("=== 恢复 cmd_config.json ===")
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
current_backup = CURRENT_CONFIG + '.backup_before_restore_' + timestamp
shutil.copy2(CURRENT_CONFIG, current_backup)
print("[OK] 已备份当前配置到: %s" % current_backup)

shutil.copy2(BACKUP_CONFIG, CURRENT_CONFIG)
print("[OK] 已用备份配置替换当前配置")

BACKUP_ABCONF = '/Users/dianchi/Openclaw/data.backup.20260329_165710/config/abconf_4b8957bf-4ed1-4e78-a702-aa6ea7ff2fb0.json'
CURRENT_ABCONF = '/Users/dianchi/Openclaw/data/config/abconf_4b8957bf-4ed1-4e78-a702-aa6ea7ff2fb0.json'

print("\n=== 恢复 abconf 配置 ===")
abconf_backup = CURRENT_ABCONF + '.backup_before_restore_' + timestamp
shutil.copy2(CURRENT_ABCONF, abconf_backup)
print("[OK] 已备份当前 abconf 到: %s" % abconf_backup)

shutil.copy2(BACKUP_ABCONF, CURRENT_ABCONF)
print("[OK] 已用备份 abconf 替换当前 abconf")

print("\n" + "="*50)
print("[SUCCESS] 配置文件恢复完成!")
print("="*50)
