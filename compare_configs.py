
import subprocess
import json
import tempfile
import os

# 获取 git 中的 cmd_config.json
try:
    result = subprocess.run(
        ['git', 'show', '3032a97:data/cmd_config.json'],
        capture_output=True,
        text=True,
        cwd='/Users/dianchi/Openclaw'
    )
    git_config = json.loads(result.stdout)
    print("成功读取 Git 版本的配置")
except Exception as e:
    print(f"读取 Git 版本失败: {e}")
    git_config = None

# 读取当前本地配置
try:
    with open('/Users/dianchi/Openclaw/data/cmd_config.json', 'r', encoding='utf-8') as f:
        content = f.read()
        if content.startswith('\ufeff'):
            content = content[1:]
        local_config = json.loads(content)
    print("成功读取本地配置")
except Exception as e:
    print(f"读取本地配置失败: {e}")
    local_config = None

if git_config and local_config:
    print("\n=== 配置对比 ===")
    
    # 对比模型
    git_providers = [p['id'] for p in git_config.get('provider', [])]
    local_providers = [p['id'] for p in local_config.get('provider', [])]
    print(f"\n模型数量: Git={len(git_providers)}, 本地={len(local_providers)}")
    print(f"Git 中的模型: {git_providers}")
    print(f"本地中的模型: {local_providers}")
    
    # 对比平台
    git_platforms = [p['id'] for p in git_config.get('platform', [])]
    local_platforms = [p['id'] for p in local_config.get('platform', [])]
    print(f"\n平台数量: Git={len(git_platforms)}, 本地={len(local_platforms)}")
    print(f"Git 中的平台: {git_platforms}")
    print(f"本地中的平台: {local_platforms}")
    
    # 对比默认模型
    print(f"\n默认模型:")
    print(f"  Git: {git_config['provider_settings']['default_provider_id']}")
    print(f"  本地: {local_config['provider_settings']['default_provider_id']}")
    
    # 对比管理员
    print(f"\n管理员:")
    print(f"  Git: {git_config.get('admins_id', [])}")
    print(f"  本地: {local_config.get('admins_id', [])}")

print("\n=== 结论 ===")
print("根据 git 历史和文件时间戳:")
print("1. 你在 4月4日 17:12:38 提交了完整项目（包括 data/ 配置）")
print("2. 但 cmd_config.json 的本地修改时间是 4月4日 05:24:59，早于提交时间")
print("3. 这说明: 你提交到 GitHub 的配置其实就是当前本地的配置")
print("4. 配置是在 4月3日 15:38 用 restore_config.py 从 3月29日的备份恢复的")

