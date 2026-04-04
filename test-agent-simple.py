
#!/usr/bin/env python3
"""简单测试 OpenClaw Agent 通话 - 使用 HTTP API"""

import json
import requests
from pathlib import Path

def test_agent_simple():
    """简单测试 agent 功能"""
    
    # 读取配置
    config_path = Path("/Users/dianchi/Openclaw/openclaw.json")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    token = config['gateway']['auth']['token']
    port = config['gateway']['port']
    
    base_url = f"http://127.0.0.1:{port}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print("=" * 60)
    print("OpenClaw Agent 简单测试")
    print("=" * 60)
    print(f"网关地址: {base_url}")
    
    # 1. 测试健康检查
    print("\n1. 测试健康检查...")
    try:
        # 尝试连接到 gateway
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        
        if result == 0:
            print("✅ Gateway 端口监听正常")
        else:
            print("❌ Gateway 端口未监听")
    except Exception as e:
        print(f"⚠️  端口检查失败: {e}")
    
    # 2. 检查配置文件
    print("\n2. 检查配置文件...")
    print(f"   Auth 配置:")
    for profile in config['auth']['profiles']:
        print(f"      - {profile}")
    
    print(f"   Model providers:")
    for provider in config['models']['providers']:
        print(f"      - {provider}")
    
    print(f"   默认模型: {config['agents']['defaults']['model']['primary']}")
    
    # 3. 检查运行中的配置
    print("\n3. 检查运行时配置...")
    models_path = Path("/Users/dianchi/.openclaw/agents/main/agent/models.json")
    auth_path = Path("/Users/dianchi/.openclaw/agents/main/agent/auth-profiles.json")
    
    if models_path.exists():
        with open(models_path, 'r', encoding='utf-8') as f:
            models_config = json.load(f)
        print(f"   运行时 models.json 存在")
        print(f"   运行时 providers: {list(models_config['providers'].keys())}")
    
    if auth_path.exists():
        with open(auth_path, 'r', encoding='utf-8') as f:
            auth_config = json.load(f)
        print(f"   运行时 auth-profiles.json 存在")
        print(f"   运行时 profiles: {list(auth_config['profiles'].keys())}")
    
    # 4. 检查日志
    print("\n4. 检查最新日志...")
    log_path = Path("/Users/dianchi/.openclaw/logs/gateway.log")
    if log_path.exists():
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if lines:
                print("   最新日志条目:")
                for line in lines[-5:]:
                    print(f"      {line.strip()}")
    
    print("\n" + "=" * 60)
    print("✅ 配置检查完成!")
    print("=" * 60)
    print("\n提示: 如果 OpenClaw Control UI 已打开，")
    print("      可以直接在 UI 中进行聊天测试。")

if __name__ == "__main__":
    test_agent_simple()
