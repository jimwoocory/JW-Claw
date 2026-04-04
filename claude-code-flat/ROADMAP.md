
# Claude Code Flat 开发路线图

## ✅ 第一阶段 - 核心 MVP (已完成)

- [x] 项目结构搭建
- [x] Feature Flags 系统
- [x] Permission 系统（4 种模式）
- [x] Tool 系统（build_tool 工厂）
- [x] QueryEngine 核心引擎
- [x] 基础工具实现
  - [x] FileRead
  - [x] FileWrite
  - [x] FileEdit
  - [x] Bash
  - [x] Glob
  - [x] Grep
- [x] CLI 入口

## 🚧 第二阶段 - 增强功能

- [ ] 真实 LLM API 集成（Anthropic / OpenAI）
- [ ] 流式响应支持
- [ ] Token 计数和成本追踪
- [ ] 更多工具实现
  - [ ] WebSearch
  - [ ] WebFetch
  - [ ] AgentTool
  - [ ] SendMessageTool
  - [ ] TeamCreateTool
  - [ ] TaskCreateTool
  - [ ] TodoWriteTool
- [ ] Slash 命令系统
- [ ] 记忆系统（CLAUDE.md）

## 🔮 第三阶段 - 高级功能

- [ ] MCP 集成（客户端和服务器）
- [ ] TypeScript UI（React + Ink）
- [ ] Bridge 系统（IDE 集成）
- [ ] Coordinator（多 Agent 协调）
- [ ] 插件系统
- [ ] Skill 系统

---

## 📚 参考

- [原版 Claude Code 源码](../claude-code/)
- [深度学习总结](../CLAUDE_CODE_DEEP_LEARNING.md)

