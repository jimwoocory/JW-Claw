
import hashlib
import json

print("=== 验证密码哈希 ===")
print()

# 验证密码
password = "D!anzh!1983"
computed_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
print(f"密码: {password}")
print(f"计算的哈希: {computed_hash}")

# 读取配置文件
with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

config_hash = config['dashboard']['password']
print(f"配置中的哈希: {config_hash}")
print(f"用户名: {config['dashboard']['username']}")
print()

if computed_hash == config_hash:
    print("✅ 密码哈希匹配！")
else:
    print("❌ 密码哈希不匹配！")
    print("   重新设置密码...")
    
    # 重新设置密码
    config['dashboard']['password'] = computed_hash
    with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print("✅ 密码已重新设置！")

print()
print("登录信息:")
print(f"  Dashboard: http://localhost:6185")
print(f"  用户名: {config['dashboard']['username']}")
print(f"  密码: {password}")

