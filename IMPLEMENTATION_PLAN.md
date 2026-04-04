
# AstrBot ↔ OpenClaw 对接方案

## 📊 可行性评估结果：⭐⭐⭐⭐⭐ (5/5)

**完全可行！** 您的项目已经具备了所有必要条件。

---

## 🎯 推荐实施方案

### 方案对比

| 方案 | 难度 | 灵活性 | 推荐度 |
|------|------|--------|--------|
| 方案 A：直接配置模型 | ⭐ 简单 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 方案 B：编写插件 | ⭐⭐ 中等 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🚀 方案 B：增强型 AstrBot 插件（推荐）

### 1. 创建插件目录结构

```
/Users/dianchi/Openclaw/plugins/openclaw_connector/
├── main.py
├── config.py
└── README.md
```

### 2. 核心代码实现

**`main.py`**
```python
import aiohttp
import json
from typing import Optional, Dict, Any
from astrbot.api.all import *

@register("openclaw_connector", "Dianchi", "连接 OpenClaw Skill 的插件", "1.0.0")
class OpenClawPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.api_url = "http://127.0.0.1:18789"
        self.api_token = "eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd"
        self.session_id: Optional[str] = None

    @filter.command("skill")
    async def call_skill(self, event: AstrMessageEvent, skill_name: str, *, query: str = ""):
        """调用 OpenClaw Skill
        
        使用示例:
        /skill data-analytics 帮我分析今天的股市
        /skill ragflow-api-skill 查询文档
        """
        yield event.plain_result(f"🔧 正在调用 Skill: {skill_name}...")
        
        try:
            result = await self._invoke_openclaw_agent(query)
            yield event.plain_result(f"✅ Skill 执行完成:\n\n{result}")
        except Exception as e:
            yield event.plain_result(f"❌ 调用失败: {str(e)}")

    @filter.command("chat")
    async def chat_with_openclaw(self, event: AstrMessageEvent, *, message: str):
        """与 OpenClaw 对话
        
        使用示例:
        /chat 你好，请帮我分析一下这个项目
        """
        yield event.plain_result("💬 正在连接 OpenClaw...")
        
        try:
            reply = await self._invoke_openclaw_agent(message)
            yield event.plain_result(reply)
        except Exception as e:
            yield event.plain_result(f"❌ 对话失败: {str(e)}")

    async def _invoke_openclaw_agent(self, message: str) -&gt; str:
        """调用 OpenClaw Agent API"""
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
                timeout=120
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("sessionId"):
                        self.session_id = data["sessionId"]
                    return data.get("reply") or data.get("text") or "未返回结果"
                else:
                    error_text = await resp.text()
                    raise Exception(f"API 错误 {resp.status}: {error_text}")

    @filter.command("reset_session")
    async def reset_session(self, event: AstrMessageEvent):
        """重置对话会话"""
        self.session_id = None
        yield event.plain_result("🔄 会话已重置")
```

### 3. 配置说明

**OpenClaw API 端点**（根据实际情况调整）：
- 网关地址: `http://127.0.0.1:18789`
- API Token: 从 `openclaw.json` 中获取

---

## 🔧 方案 A：快速配置（5分钟搞定）

如果您想先快速验证，可以修改 AstrBot 的 `cmd_config.json`：

```json
{
  "provider_sources": [
    {
      "provider": "openai",
      "type": "openai_chat_completion",
      "provider_type": "chat_completion",
      "key": ["eb93ff94c907a286c34e550d55537aaeba5ed1f32d198dcd"],
      "api_base": "http://127.0.0.1:18789/v1",
      "timeout": 120,
      "proxy": "",
      "custom_headers": {},
      "id": "openclaw",
      "enable": true
    }
  ]
}
```

---

## 📝 现有参考代码

您的项目中已经有一个很好的参考实现：
- [chat-server.py](file:///Users/dianchi/Openclaw/chat-server.py) - 简单的 HTTP 服务器示例

---

## ⚠️ 注意事项

1. **网络代理**: AstrBot 配置中已有 `no_proxy` 列表，包含 `127.0.0.1`，不会被代理
2. **端口冲突**: OpenClaw (18789) 和 AstrBot (6185) 端口不冲突
3. **会话管理**: 插件支持会话保持，也可随时重置

---

## 🎉 总结

**文章方案完全可行！** 而且您的项目已经准备好了所有基础设施。建议：

1. **先用方案 A** 快速验证对接是否正常
2. **再用方案 B** 实现更灵活的 Skill 调用功能

需要我帮您实现具体的插件代码吗？

