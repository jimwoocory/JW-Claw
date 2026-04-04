
import aiohttp
import asyncio
import json

API_URL = "http://127.0.0.1:18789"
API_TOKEN = "eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd"

async def test_health():
    print("=== Testing Health Check ===")
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{API_URL}/health") as resp:
            print(f"Status: {resp.status}")
            data = await resp.json()
            print(f"Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
    return data.get("ok", False)

async def test_agent(message):
    print(f"\n=== Testing Agent with message: {message} ===")
    headers = {
        "Authorization": "Bearer " + API_TOKEN,
        "Content-Type": "application/json"
    }
    
    payload = {
        "message": message,
        "json": True
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{API_URL}/api/agent",
            json=payload,
            headers=headers
        ) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                data = await resp.json()
                print(f"Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
                return data
            else:
                error_text = await resp.text()
                print(f"Error: {error_text}")
                return None

async def main():
    print("OpenClaw Gateway API Test")
    print("=" * 50)
    
    ok = await test_health()
    if not ok:
        print("\n❌ Health check failed!")
        return
    
    result = await test_agent("你好，请介绍一下你自己")
    if result:
        print("\n✅ API is working correctly!")
    else:
        print("\n❌ API test failed")

if __name__ == "__main__":
    asyncio.run(main())

