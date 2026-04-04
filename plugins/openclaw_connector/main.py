
import aiohttp
import json
from typing import Optional, Dict, Any
from pathlib import Path
from astrbot.api.all import *

CONFIG_PATH = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "api_url": "http://127.0.0.1:18789",
    "api_token": "eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd",
    "timeout": 120
}

def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG

def save_config(config):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

@register("openclaw_connector", "Dianchi", "连接 OpenClaw 的 AstrBot 插件", "1.1.0")
class OpenClawPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.config = load_config()
        self.api_url = self.config["api_url"]
        self.api_token = self.config["api_token"]
        self.timeout = self.config["timeout"]
        self.session_id: Optional[str] = None

    @filter.command("oc")
    async def chat_with_openclaw(self, event: AstrMessageEvent, *, message: str):
        """与 OpenClaw 对话
        
        使用示例:
        /oc 你好，请介绍一下自己
        /oc 帮我分析这个项目
        """
        if not message.strip():
            yield event.plain_result("⚠️ 请输入对话内容，例如：/oc 你好")
            return
        
        yield event.plain_result("🚀 正在连接 OpenClaw，请稍候...\n\n💡 提示：如果上下文较长，AI 可能需要更多时间思考和处理")
        
        try:
            reply = await self._invoke_openclaw(message)
            yield event.plain_result(reply)
        except Exception as e:
            yield event.plain_result(f"❌ 调用失败: {str(e)}")

    @filter.command("oc_reset")
    async def reset_session(self, event: AstrMessageEvent):
        """重置 OpenClaw 对话会话"""
        self.session_id = None
        yield event.plain_result("🔄 会话已重置，下次对话将开启新会话")

    @filter.command("oc_config")
    async def show_config(self, event: AstrMessageEvent):
        """显示当前配置"""
        config_display = {
            "api_url": self.api_url,
            "api_token": self.api_token[:10] + "..." if len(self.api_token) &gt; 10 else self.api_token,
            "timeout": self.timeout,
            "session_id": self.session_id or "None"
        }
        yield event.plain_result(f"⚙️ 当前配置:\n```json\n{json.dumps(config_display, indent=2, ensure_ascii=False)}\n```")

    @filter.command("oc_set_url")
    async def set_api_url(self, event: AstrMessageEvent, url: str):
        """设置 OpenClaw API 地址
        
        使用示例:
        /oc_set_url http://127.0.0.1:18789
        """
        self.api_url = url.rstrip("/")
        self.config["api_url"] = self.api_url
        save_config(self.config)
        yield event.plain_result(f"✅ API 地址已设置为: {self.api_url}")

    @filter.command("oc_set_token")
    async def set_api_token(self, event: AstrMessageEvent, token: str):
        """设置 OpenClaw API Token
        
        使用示例:
        /oc_set_token your_token_here
        """
        self.api_token = token
        self.config["api_token"] = self.api_token
        save_config(self.config)
        yield event.plain_result("✅ API Token 已更新")

    async def _invoke_openclaw(self, message: str) -&gt; str:
        """调用 OpenClaw Agent"""
        headers = {
            "Authorization": f"Bearer {self.api_token}",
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
                f"{self.api_url}/api/agent",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("sessionId"):
                        self.session_id = data["sessionId"]
                    return data.get("reply") or data.get("text") or "未返回结果"
                else:
                    error_text = await resp.text()
                    raise Exception(f"HTTP {resp.status}: {error_text}")

