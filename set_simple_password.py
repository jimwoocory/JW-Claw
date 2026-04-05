
import hashlib
import json

print("=== 设置简单测试密码 ===")
print()

# 设置一个简单的密码
simple_password = "123456"
simple_hash = hashlib.md5(simple_password.encode('utf-8')).hexdigest()

print(f"简单密码: {simple_password}")
print(f"MD5 哈希: {simple_hash}")
print()

# 读取并更新配置
with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

config['dashboard']['password'] = simple_hash

with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)

print("✅ 已设置简单密码！")
print()
print("现在请重启 AstrBot，然后用以下信息登录：")
print(f"  用户名: {config['dashboard']['username']}")
print(f"  密码: {simple_password}")

