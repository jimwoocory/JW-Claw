
# Claude Code Flat

&gt; Claude Code 的开源平替实现 - 基于泄露源码的架构重新实现

---

## 📋 项目概述

这是一个基于 Claude Code 泄露源码架构重新实现的开源版本。目标是：

- 🔄 **架构复刻** - 保留原版的核心设计模式
- 🐍 **Python 核心** - 用 Python 实现核心引擎和工具
- 🎨 **可选 TS UI** - 用 TypeScript + React 实现终端 UI
- 🔌 **Openclaw 集成** - 可与你的 Openclaw 项目配合使用

---

## 🏗️ 项目结构

```
claude-code-flat/
├── README.md
├── pyproject.toml              # Python 配置
├── package.json                # TypeScript 配置（可选）
├── src/
│   └── python/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── query_engine.py    # QueryEngine 复刻
│       │   ├── tool.py            # 工具基类和工厂
│       │   ├── permission.py      # 权限系统
│       │   └── feature_flags.py   # 功能标志
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── file_read.py
│       │   ├── file_write.py
│       │   ├── file_edit.py
│       │   ├── bash.py
│       │   ├── glob.py
│       │   └── grep.py
│       ├── commands/
│       │   └── __init__.py
│       ├── services/
│       │   ├── api/
│       │   └── __init__.py
│       ├── cli.py                 # CLI 入口
│       └── repl.py                # REPL
├── examples/
│   └── basic_usage.py
├── docs/
├── .env.example
└── ROADMAP.md
```

---

## 🚀 快速开始

### 安装

```bash
cd /Users/dianchi/Openclaw/claude-code-flat

# 安装 Python 依赖
pip install -e .
```

### 使用

```bash
# 启动 REPL
claude-flat repl

# 或直接运行命令
claude-flat --help
```

---

## 📦 核心功能

### 第一阶段（已实现）

- [x] **QueryEngine** - 核心 LLM 引擎
- [x] **Tool System** - 统一的工具工厂模式
- [x] **Feature Flags** - 功能标志系统
- [x] **Permission System** - 4 种权限模式
- [x] **基础工具** - FileRead、FileWrite、Bash、Glob、Grep
- [x] **CLI** - 命令行界面

### 第二阶段（计划中）

- [ ] 真实 LLM API 集成
- [ ] 流式响应支持
- [ ] Token 计数和成本追踪
- [ ] 更多工具实现
- [ ] Slash 命令系统
- [ ] 记忆系统

### 第三阶段（未来）

- [ ] MCP 集成
- [ ] TypeScript UI
- [ ] Bridge 系统
- [ ] Coordinator

---

## 📚 学习资源

- [原版 Claude Code 源码](../claude-code/)
- [深度学习总结](../CLAUDE_CODE_DEEP_LEARNING.md)
- [Openclaw 改进建议](../OPENCLAW_IMPROVEMENTS.md)

---

## 📄 许可证

MIT License - 仅供学习和研究使用。

