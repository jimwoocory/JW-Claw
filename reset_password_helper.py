
import hashlib

def md5_hash(text):
    return hashlib.md5(text.encode('utf-8')).hexdigest()

print("=== AstrBot Dashboard 密码重置工具 ===")
print()

# 常见密码测试
common_passwords = [
    "astrbot",
    "admin", 
    "123456",
    "password",
    "Dianchi.boss",
    "dianchi",
]

print("当前配置中的密码哈希:")
print("  Dianchi.boss 用户: 5f3319249d1067792c0cc8b0a4a415e0")
print("  astrbot 用户 (备份): 77b90590a8945a7d36c963981a307dc9")
print()

print("尝试常见密码...")
for pwd in common_passwords:
    h = md5_hash(pwd)
    print(f"  '{pwd}' -&gt; {h}")

print()
print("=== 建议重置的密码 ===")
new_password = "astrbot123"
new_hash = md5_hash(new_password)
print(f"新密码: {new_password}")
print(f"MD5 哈希: {new_hash}")
print()
print("你可以用这个密码，或者告诉我你想设置什么密码！")

