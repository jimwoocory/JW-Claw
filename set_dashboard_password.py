
import hashlib
import json
import shutil
from datetime import datetime

# 计算密码的 MD5 哈希
new_password = "D!anzh!1983"
new_password_hash = hashlib.md5(new_password.encode('utf-8')).hexdigest()

print("=== 设置 AstrBot Dashboard 密码 ===")
print(f"用户名: Dianchi.boss")
print(f"新密码: {new_password}")
print(f"MD5 哈希: {new_password_hash}")
print()

# 配置文件路径
config_path = '/Users/dianchi/Openclaw/data/cmd_config.json'

# 备份当前配置
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup_path = config_path + '.backup_before_password_change_' + timestamp
shutil.copy2(config_path, backup_path)
print(f"[OK] 已备份当前配置到: {backup_path}")

# 读取配置文件
with open(config_path, 'r', encoding='utf-8') as f:
    content = f.read()
    if content.startswith('\ufeff'):
        content = content[1:]
    config = json.loads(content)

# 更新密码
config['dashboard']['password'] = new_password_hash

# 保存配置
with open(config_path, 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)

print(f"[OK] 密码已更新！")
print()
print("=== 登录信息 ===")
print(f"Dashboard 地址: http://localhost:6185")
print(f"用户名: Dianchi.boss")
print(f"密码: {new_password}")
print()
print("请重启 AstrBot 使配置生效！")

