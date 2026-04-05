
import json

# 加载当前配置和备份配置
with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'r', encoding='utf-8') as f:
    current_config = json.load(f)

with open('/Users/dianchi/Openclaw/data/cmd_config.json.backup_before_restore_20260403_153843', 'r', encoding='utf-8') as f:
    backup_config = json.load(f)

print("=== AstrBot 配置变更分析 ===")
print(f"恢复时间: 2026-04-03 15:38:43")
print()

# 检查主要差异
print("【主要变更】")

# 1. 对比 providers
current_providers = [p['id'] for p in current_config.get('provider', [])]
backup_providers = [p['id'] for p in backup_config.get('provider', [])]
print(f"- 模型提供者 (provider): {len(backup_providers)} → {len(current_providers)}")
if set(current_providers) - set(backup_providers):
    print(f"  新增: {set(current_providers) - set(backup_providers)}")

# 2. 对比 provider_sources
current_sources = [s['id'] for s in current_config.get('provider_sources', [])]
backup_sources = [s['id'] for s in backup_config.get('provider_sources', [])]
print(f"- 模型源 (provider_sources): {len(backup_sources)} → {len(current_sources)}")

# 3. 对比平台
current_platforms = [p['id'] for p in current_config.get('platform', [])]
backup_platforms = [p['id'] for p in backup_config.get('platform', [])]
print(f"- 消息平台 (platform): {len(backup_platforms)} → {len(current_platforms)}")
if current_platforms:
    print(f"  当前平台: {current_platforms}")

# 4. 对比管理员
current_admins = current_config.get('admins_id', [])
backup_admins = backup_config.get('admins_id', [])
print(f"- 管理员 (admins_id): {len(backup_admins)} → {len(current_admins)}")
print(f"  当前管理员: {current_admins}")

# 5. 默认模型
print(f"- 默认模型: {backup_config['provider_settings']['default_provider_id']} → {current_config['provider_settings']['default_provider_id']}")

# 6. Dashboard 用户名密码
print(f"- Dashboard 用户名: {backup_config['dashboard']['username']} → {current_config['dashboard']['username']}")

print()
print("【原因分析】")
print("1. 配置文件被 restore_config.py 脚本恢复")
print("2. 恢复源: data.backup.20260329_165710/")
print("3. 这次恢复操作重新添加了模型配置、平台配置和管理员配置")

