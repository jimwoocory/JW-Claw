
import aiohttp
import asyncio

API_URL = "http://127.0.0.1:18789"
API_TOKEN = "eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd"

async def test_endpoint(path, method="GET", data=None):
    headers = {
        "Authorization": "Bearer " + API_TOKEN,
        "Content-Type": "application/json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            if method == "GET":
                async with session.get(f"{API_URL}{path}", headers=headers) as resp:
                    return resp.status, await resp.text()
            else:
                async with session.post(f"{API_URL}{path}", json=data, headers=headers) as resp:
                    return resp.status, await resp.text()
    except Exception as e:
        return None, str(e)

async def main():
    print("Testing OpenClaw Gateway endpoints...")
    print("=" * 60)
    
    endpoints = [
        ("/", "GET"),
        ("/health", "GET"),
        ("/api", "GET"),
        ("/api/agent", "POST", {"message": "test"}),
        ("/api/v1/agent", "POST", {"message": "test"}),
        ("/chat", "POST", {"message": "test"}),
        ("/api/chat", "POST", {"message": "test"}),
    ]
    
    for path, method, *data in endpoints:
        payload = data[0] if data else None
        status, text = await test_endpoint(path, method, payload)
        print(f"{method:6} {path:20} -> Status: {status}")
        if status and status != 404:
            print(f"  Response: {text[:200]}")

if __name__ == "__main__":
    asyncio.run(main())

