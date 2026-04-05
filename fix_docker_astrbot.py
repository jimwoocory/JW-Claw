
import subprocess
import time
import sys

def run_cmd(cmd):
    print(f"$ {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return result.returncode
    except Exception as e:
        print(f"Error: {e}")
        return 1

print("="*60)
print("修复 Docker AstrBot")
print("="*60)

# 1. 强制删除容器
print("\n1. 强制删除容器...")
run_cmd("docker rm -f openclaw-astrbot-1 2&gt;/dev/null || true")
time.sleep(2)

# 2. 删除 volume
print("\n2. 删除 volume...")
run_cmd("docker volume rm openclaw_astrbot-data 2&gt;/dev/null || true")
time.sleep(1)

# 3. 验证本地配置
print("\n3. 验证本地配置...")
import hashlib
import json
import os

local_config_path = "/Users/dianchi/Openclaw/data/cmd_config.json"
with open(local_config_path, 'r', encoding='utf-8') as f:
    config = json.load(f)

password = "123456"
computed_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
print(f"   用户名: {config['dashboard']['username']}")
print(f"   密码: {password}")
print(f"   配置哈希: {config['dashboard']['password']}")
print(f"   计算哈希: {computed_hash}")

# 4. 重新启动
print("\n4. 重新启动 AstrBot...")
run_cmd("docker-compose up -d astrbot")
time.sleep(5)

# 5. 检查状态
print("\n5. 检查容器状态...")
run_cmd("docker ps | grep astrbot")

print("\n" + "="*60)
print("登录信息:")
print(f"  Dashboard: http://localhost:6185")
print(f"  用户名: {config['dashboard']['username']}")
print(f"  密码: {password}")
print("="*60)

