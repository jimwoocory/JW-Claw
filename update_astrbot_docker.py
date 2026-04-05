
import os
import shutil
from datetime import datetime

print("=== 更新 Docker 中的 AstrBot 配置")
print("="*50)

# 先停止并删除旧的 volume 和容器
print("1. 停止并删除旧容器...")
os.system("docker-compose stop astrbot 2&gt;/dev/null")
os.system("docker-compose rm -f astrbot 2&gt;/dev/null")
print("   完成")

# 删除旧的 volume
print("2. 删除旧的 Docker volume...")
os.system("docker volume rm openclaw_astrbot-data 2&gt;/dev/null")
print("   完成")

# 重新构建并启动
print("3. 重新构建并启动 AstrBot...")
os.system("docker-compose up -d --build astrbot")
print("   完成")

print()
print("="*50)
print("✅ AstrBot 已更新完成！")
print()
print("登录信息:")
print("  Dashboard: http://localhost:6185")
print("  用户名: Dianchi.boss")
print("  密码: D!anzh!1983")

