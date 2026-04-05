
#!/usr/bin/env python3
import os
import subprocess
import time
import signal

print("="*60)
print("完全重启 AstrBot")
print("="*60)

# 1. 杀掉所有 AstrBot 进程
print("\n1. 查找并杀掉所有 AstrBot 进程...")
try:
    result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        if 'astrbot' in line and 'grep' not in line:
            parts = line.split()
            pid = parts[1]
            print(f"   杀掉进程 {pid}")
            try:
                os.kill(int(pid), signal.SIGKILL)
            except:
                pass
    time.sleep(2)
except Exception as e:
    print(f"   错误: {e}")

# 2. 删除锁文件
print("\n2. 删除锁文件...")
lock_file = "/Users/dianchi/Openclaw/astrbot.lock"
if os.path.exists(lock_file):
    os.remove(lock_file)
    print("   已删除")

# 3. 验证配置
print("\n3. 验证配置...")
import hashlib
import json
with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

password = "123456"
computed_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
print(f"   用户名: {config['dashboard']['username']}")
print(f"   密码: {password}")
print(f"   配置哈希: {config['dashboard']['password']}")
print(f"   计算哈希: {computed_hash}")

if config['dashboard']['password'] == computed_hash:
    print("   ✅ 配置正确")
else:
    print("   ❌ 配置不匹配，重新设置...")
    config['dashboard']['password'] = computed_hash
    with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print("   ✅ 已重新设置")

# 4. 启动 AstrBot
print("\n4. 启动 AstrBot...")
print("   请在新终端运行: /Users/dianchi/.local/bin/astrbot run")
print()
print("="*60)
print("登录信息:")
print(f"  Dashboard: http://localhost:6185")
print(f"  用户名: {config['dashboard']['username']}")
print(f"  密码: {password}")
print("="*60)

