
# OpenClaw Core v2 - AstrBot 插件

## 📦 插件信息

- **插件名称**: `openclaw_core_v2`
- **版本**: 2.0.0
- **作者**: OpenClaw Team
- **功能**: 模块化 Openclaw Core 插件（命令以 /oc2_ 开头）

## 📁 文件结构

```
openclaw_core_v2/
├── __init__.py
├── main.py              # 主入口 + 所有命令
├── config.json          # 配置文件
├── README.md            # 说明文档
└── core/                # 核心模块（业务逻辑）
    ├── __init__.py
    ├── feature_flags.py # 功能标志
    ├── permissions.py   # 权限系统
    ├── tasks.py         # 任务系统
    └── memory.py        # 记忆系统
```

## 🚀 使用方法

重启 AstrBot 即可加载插件！

## 💬 命令列表（注意：以 /oc2_ 开头）

### 核心命令

| 命令 | 说明 |
|------|------|
| `/oc2_core` | 显示所有 Openclaw Core v2 命令帮助 |
| `/oc2_core_about` | 关于 Openclaw Core v2 的详细介绍 |
| `/oc2_demo` | 快速演示功能 |

### 功能标志系统

| 命令 | 说明 |
|------|------|
| `/oc2_flags` | 查看所有功能标志状态 |
| `/oc2_flags_enable &lt;flag&gt;` | 启用功能 |
| `/oc2_flags_disable &lt;flag&gt;` | 禁用功能 |

### 权限系统

| 命令 | 说明 |
|------|------|
| `/oc2_perms` | 查看当前权限规则 |
| `/oc2_perms_add &lt;pattern&gt; &lt;allow/deny&gt;` | 添加权限规则 |
| `/oc2_perms_mode &lt;mode&gt;` | 设置权限模式 |

### 任务系统

| 命令 | 说明 |
|------|------|
| `/oc2_tasks` | 列出所有任务 |
| `/oc2_task_create &lt;command&gt;` | 创建 Shell 任务 |

### 记忆系统

| 命令 | 说明 |
|------|------|
| `/oc2_memory` | 列出记忆 |
| `/oc2_memory_add &lt;content&gt;` | 添加记忆 |
| `/oc2_memory_search &lt;query&gt;` | 搜索记忆 |

## 🎯 设计说明

- **v1 插件**（`/oc_` 开头）: 单文件简化版，稳定可靠
- **v2 插件**（`/oc2_` 开头）: 模块化设计，核心逻辑在 `core/` 目录

两个插件可以同时使用！

