
import json
import os

config_path = os.path.expanduser('~/.openclaw/openclaw.json')

with open(config_path, 'r', encoding='utf-8') as f:
    config = json.load(f)

if 'plugins' in config:
    if 'load' in config['plugins'] and 'paths' in config['plugins']['load']:
        config['plugins']['load']['paths'] = [
            p for p in config['plugins']['load']['paths']
            if 'memory-lancedb-pro' not in p
        ]
    
    if 'slots' in config['plugins']:
        if 'memory' in config['plugins']['slots']:
            del config['plugins']['slots']['memory']

with open(config_path, 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)

print('✅ 配置已修复！移除了 memory-lancedb-pro 插件引用')

