
# Openclaw Core 集成 Skill

**Name**: Openclaw Core 集成
**Description**: 通过 AstrBot 机器人使用 Openclaw Core 的所有增强功能
**Version**: 1.0.0
**Author**: OpenClaw Team

## 功能概述

这个 Skill 让你可以通过 AstrBot 机器人来使用你基于 Claude Code 源码创建的 openclaw_core 模块的所有功能。

## 已创建的文件

✅ `data/plugins/openclaw_core/main.py` - AstrBot 插件主文件
✅ `data/plugins/openclaw_core/config.json` - 插件配置
✅ `data/plugins/openclaw_core/README.md` - 插件文档

## 使用方法

### 1. 重启 AstrBot 加载插件

首先需要重启 AstrBot 来加载新插件。

### 2. 使用命令

在 AstrBot 聊天中使用以下命令：

#### 基础命令
- `/oc_core` - 显示所有可用命令帮助
- `/oc_core_about` - 关于 Openclaw Core 的详细介绍
- `/oc_demo` - 快速演示功能

#### 功能标志系统
- `/oc_flags` - 查看所有功能标志状态
- `/oc_flags_enable &lt;flag&gt;` - 启用功能（如 RAGFLOW）
- `/oc_flags_disable &lt;flag&gt;` - 禁用功能

#### 权限系统
- `/oc_perms` - 查看当前权限规则
- `/oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt;` - 添加权限规则
- `/oc_perms_mode &lt;mode&gt;` - 设置权限模式

#### 任务系统
- `/oc_tasks` - 列出所有任务
- `/oc_task_create &lt;command&gt;` - 创建 Shell 任务

#### 记忆系统
- `/oc_memory` - 列出记忆
- `/oc_memory_add &lt;content&gt;` - 添加记忆
- `/oc_memory_search &lt;query&gt;` - 搜索记忆

#### Coordinator（多 Agent）
- `/oc_agents` - 列出 Agent
- `/oc_agent_create &lt;name&gt;` - 创建 Agent

## 快速开始示例

```
# 1. 查看所有功能
/oc_core

# 2. 运行演示
/oc_demo

# 3. 查看功能标志
/oc_flags

# 4. 添加一条记忆
/oc_memory_add 今天完成了 openclaw_core 集成

# 5. 搜索记忆
/oc_memory_search 集成

# 6. 创建一个任务
/oc_task_create ls -la
```

## Openclaw Core 包含的功能

### 第一优先（高价值，低/中复杂度）
- ✅ 功能标志系统 (`feature_flags.py`)
- ✅ 统一工具工厂 (`tool_factory.py`)
- ✅ 权限系统 (`permission_system.py`)
- ✅ 启动优化 (`startup_optimizer.py`)
- ✅ MCP 集成 (`mcp.py`)
- ✅ ClawTeam 任务系统 (`tasks.py`)
- ✅ 记忆系统增强 (`memory.py`)

### 第二优先（中价值，中复杂度）
- ✅ Slash 命令系统 (`commands.py`)
- ✅ Coordinator 增强 (`coordinator.py`)
- ✅ 插件系统 (`plugins.py`)

### 第三优先（低/中价值，高复杂度）
- ✅ UI 增强 (`ui_enhanced.py`)
- ✅ Bridge 系统（IDE 集成）(`bridge.py`)
- ✅ Skill 系统增强 (`skills_enhanced.py`)
- ✅ Voice Mode (`voice_mode.py`)
- ✅ Proactive 模式 &amp; Kairos (`proactive_kairos.py`)

## 注意事项

1. 插件需要 `openclaw_core` 目录存在于 OpenClaw 项目根目录
2. 首次使用需要重启 AstrBot 来加载插件
3. 所有功能都是零风险的，只添加了新文件，没有修改任何现有 Openclaw 文件
4. 如果需要，可以随时删除 `data/plugins/openclaw_core/` 文件夹来移除插件

## 下一步

你可以：
1. 重启 AstrBot 加载插件
2. 使用 `/oc_demo` 快速体验
3. 探索各项功能
4. 根据需要扩展更多命令

## 技术支持

如有问题，请检查：
- `openclaw_core/` 目录是否存在
- AstrBot 是否正确重启
- Python 路径是否正确配置

---

**祝你使用愉快！🦞**

