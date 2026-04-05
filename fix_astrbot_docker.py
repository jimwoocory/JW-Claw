
import subprocess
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
print("更新 AstrBot Docker 配置")
print("="*60)

# 1. 停止 astrbot 容器
print("\n1. 停止 astrbot 容器...")
run_cmd("docker-compose stop astrbot")

# 2. 删除 astrbot 容器
print("\n2. 删除 astrbot 容器...")
run_cmd("docker-compose rm -f astrbot")

# 3. 删除旧的 volume
print("\n3. 删除旧的 Docker volume...")
run_cmd("docker volume rm openclaw_astrbot-data")

# 4. 重新启动 astrbot
print("\n4. 重新启动 astrbot...")
run_cmd("docker-compose up -d astrbot")

# 5. 检查状态
print("\n5. 检查容器状态...")
run_cmd("docker ps | grep astrbot")

print("\n" + "="*60)
print("完成！")
print("="*60)
print("\n登录信息:")
print("  Dashboard: http://localhost:6185")
print("  用户名: Dianchi.boss")
print("  密码: D!anzh!1983")

