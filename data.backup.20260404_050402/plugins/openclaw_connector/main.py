
import aiohttp
import json
from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, filter

@star.register("openclaw_connector", "Dianchi", "连接 OpenClaw 的 AstrBot 插件", "1.0.0")
class OpenClawPlugin(star.Star):
    def __init__(self, context):
        super().__init__(context)
        self.api_url = "http://127.0.0.1:18789"
        self.api_token = "eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd"
        self.session_id = None

    @filter.command("oc")
    async def chat_with_openclaw(self, event: AstrMessageEvent, *, message):
        """与 OpenClaw 对话"""
        if not message.strip():
            yield event.plain_result("请输入对话内容，例如：/oc 你好")
            return
        
        yield event.plain_result("正在连接 OpenClaw...")
        
        try:
            reply = await self._invoke_openclaw(message)
            yield event.plain_result(reply)
        except Exception as e:
            yield event.plain_result("调用失败: " + str(e))

    async def _invoke_openclaw(self, message):
        """调用 OpenClaw Agent"""
        headers = {
            "Authorization": "Bearer " + self.api_token,
            "Content-Type": "application/json"
        }
        
        payload = {
            "message": message,
            "json": True
        }
        
        if self.session_id:
            payload["sessionId"] = self.session_id

        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_url + "/api/agent",
                json=payload,
                headers=headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("sessionId"):
                        self.session_id = data["sessionId"]
                    result = data.get("reply")
                    if not result:
                        result = data.get("text")
                    if not result:
                        result = "未返回结果"
                    return result
                else:
                    error_text = await resp.text()
                    raise Exception("HTTP " + str(resp.status) + ": " + error_text)

