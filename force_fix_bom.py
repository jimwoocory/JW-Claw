
#!/usr/bin/env python3
import os
import json

def force_fix_bom(file_path):
    """强制移除 JSON 文件中的 BOM 标记"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        
        # 移除 BOM
        if content.startswith(b'\xef\xbb\xbf'):
            content = content[3:]
        
        # 尝试解析 JSON
        try:
            data = json.loads(content.decode('utf-8'))
            # 重新写回（确保没有 BOM）
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✅ 已修复: {file_path}")
            return True
        except Exception as e:
            print(f"❌ JSON 解析失败 {file_path}: {e}")
            # 只移除 BOM，保留原样
            with open(file_path, 'wb') as f:
                f.write(content)
            print(f"⚠️  已移除 BOM 但保留原样: {file_path}")
            return True
    except Exception as e:
        print(f"❌ 处理失败 {file_path}: {e}")
        return False

print("="*60)
print("强制修复所有 JSON 文件的 BOM 问题")
print("="*60)

# 处理 cmd_config.json
cmd_config = "/Users/dianchi/Openclaw/data/cmd_config.json"
if os.path.exists(cmd_config):
    force_fix_bom(cmd_config)

# 处理 config 目录下的所有文件
config_dir = "/Users/dianchi/Openclaw/data/config"
if os.path.exists(config_dir):
    for f in os.listdir(config_dir):
        if f.endswith('.json'):
            force_fix_bom(os.path.join(config_dir, f))

print("\n完成！")

