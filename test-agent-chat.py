
#!/usr/bin/env python3
"""测试 OpenClaw Agent 通话功能"""

import json
import asyncio
import websockets
from pathlib import Path

async def test_agent_chat():
    """测试 agent 聊天功能"""
    
    # 读取配置获取 token
    config_path = Path("/Users/dianchi/Openclaw/openclaw.json")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    token = config['gateway']['auth']['token']
    port = config['gateway']['port']
    
    uri = f"ws://127.0.0.1:{port}"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    print("=" * 60)
    print("OpenClaw Agent 通话测试")
    print("=" * 60)
    print(f"连接到: {uri}")
    
    try:
        async with websockets.connect(uri, extra_headers=headers) as websocket:
            print("✅ 连接成功!")
            
            # 1. 发送 ping 测试
            print("\n1. 发送 ping 测试...")
            ping_msg = {
                "type": "ping",
                "id": "test-ping-1"
            }
            await websocket.send(json.dumps(ping_msg))
            response = await websocket.recv()
            print(f"✅ 收到响应: {response[:100]}...")
            
            # 2. 获取模型列表
            print("\n2. 获取模型列表...")
            models_msg = {
                "type": "models.list",
                "id": "test-models-1"
            }
            await websocket.send(json.dumps(models_msg))
            response = await websocket.recv()
            response_data = json.loads(response)
            print(f"✅ 模型列表获取成功")
            if 'models' in response_data:
                print(f"   可用模型数量: {len(response_data['models'])}")
            
            # 3. 简单聊天测试
            print("\n3. 简单聊天测试...")
            chat_msg = {
                "type": "chat.request",
                "id": "test-chat-1",
                "agentId": "main",
                "messages": [
                    {
                        "role": "user",
                        "content": "你好，请简单介绍一下你自己"
                    }
                ]
            }
            await websocket.send(json.dumps(chat_msg))
            print("✅ 聊天请求已发送")
            
            # 等待响应
            print("等待响应...")
            full_response = ""
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=30)
                    data = json.loads(response)
                    
                    if data.get('type') == 'chat.response':
                        if 'delta' in data:
                            full_response += data['delta']
                            print(data['delta'], end='', flush=True)
                        if data.get('done', False):
                            print("\n✅ 聊天完成!")
                            break
                    elif data.get('type') == 'error':
                        print(f"\n❌ 错误: {data.get('error')}")
                        break
                except asyncio.TimeoutError:
                    print("\n⚠️ 响应超时")
                    break
            
            print("\n" + "=" * 60)
            print("✅ 测试完成!")
            print("=" * 60)
            
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_agent_chat())
