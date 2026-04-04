
# Claude Code Flat 使用方式

这个项目有多种灵活的使用方式，不一定非要集成 LLM API！

---

## 🎯 三种主要使用方式

### 方式 1：纯工具执行框架（无 LLM）

**用途**：只作为一个工具执行框架，不依赖 LLM

**特点**：
- ✅ 不需要 API Key
- ✅ 可以独立运行
- ✅ 用于自动化工具执行

**示例**：
```python
from claude_flat.core import QueryEngine, QueryEngineConfig, ToolContext
from claude_flat.tools import GlobTool, GrepTool, BashTool

config = QueryEngineConfig()
engine = QueryEngine(config)
engine.register_tools([GlobTool(), GrepTool(), BashTool()])
engine.set_context(cwd="/your/project")

context = engine._tool_context

# 直接执行工具
result = await GlobTool().execute({"pattern": "*.py"}, context)
print(result)
```

---

### 方式 2：与你的 Openclaw 集成（推荐）

**用途**：利用你现有的 Openclaw 配置和模型

**特点**：
- ✅ 复用你现有的配置（openclaw.json）
- ✅ 使用你的模型（doubao-seed-2.0-pro、claude-opus 等）
- ✅ 通过 Openclaw Gateway (18789) 调用

**示例**：
```python
import json
import aiohttp
from claude_flat.core import QueryEngine, QueryEngineConfig
from claude_flat.tools import FileReadTool, BashTool

# 从你的 openclaw.json 读取配置
with open("/Users/dianchi/Openclaw/openclaw.json") as f:
    config = json.load(f)

# 创建与 Openclaw 集成的 QueryEngine
class OpenClawQueryEngine(QueryEngine):
    async def _call_llm(self):
        """通过 Openclaw Gateway 调用"""
        headers = {
            "Authorization": f"Bearer {config['gateway']['auth']['token']}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                "http://127.0.0.1:18789/api/agent",
                json={"message": "..."},
                headers=headers
            ) as resp:
                data = await resp.json()
                # 处理响应...

# 使用
engine = OpenClawQueryEngine(QueryEngineConfig())
engine.register_tools([FileReadTool(), BashTool()])
```

---

### 方式 3：独立 LLM 集成（可选）

**用途**：作为独立项目，集成任意 LLM API

**特点**：
- ✅ 可以集成 Anthropic、OpenAI、火山引擎等
- ✅ 完全独立运行
- ✅ 灵活切换模型

**示例**：
```python
from claude_flat.core import QueryEngine, QueryEngineConfig
from claude_flat.tools import FileReadTool, BashTool

# 集成 Anthropic
config = QueryEngineConfig(
    model="claude-3-sonnet-20240229",
    api_key="sk-ant-...",
)

# 或集成 OpenAI
config = QueryEngineConfig(
    model="gpt-4",
    api_key="sk-...",
    api_base="https://api.openai.com/v1",
)

# 或集成火山引擎
config = QueryEngineConfig(
    model="doubao-seed-2.0-pro",
    api_key="ed4fbb58...",
    api_base="https://ark.cn-beijing.volces.com/api/coding/v3",
)

engine = QueryEngine(config)
engine.register_tools([FileReadTool(), BashTool()])
```

---

## 🎨 推荐方案

对于你的企业版 Openclaw，我推荐：

**组合方案**：
1. **核心工具系统** - 使用 Claude Code Flat 的工具框架
2. **Openclaw 集成** - 通过 Gateway 调用你的现有配置
3. **Star-Office-UI** - 继续使用你的可视化

**优势**：
- ✅ 保留你所有现有功能（RAGFlow、AstrBot、ClawTeam 等）
- ✅ 获得 Claude Code 的架构设计优势
- ✅ 渐进式改进，不需要重构

---

## 📋 你想用哪种方式？

1. **方式 1** - 纯工具框架（无 LLM）
2. **方式 2** - 与 Openclaw 集成（推荐）
3. **方式 3** - 独立 LLM 集成
4. **其他想法**？

告诉我你的选择，我来帮你实现！

