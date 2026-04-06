
# OpenClaw Core - AstrBot 插件使用说明

## 📦 插件信息

- **插件名称**: `openclaw_core`
- **版本**: 1.0.0
- **作者**: OpenClaw Team
- **功能**: 集成 Openclaw Core 功能（无外部依赖）

---

## 🚀 快速开始

### 安装插件

插件目录已存在于：
```
/Users/dianchi/Openclaw/data/plugins/openclaw_core/
```

### 加载插件

重启 AstrBot，插件会自动加载！

---

## 💬 命令列表

### 核心命令

| 命令 | 说明 |
|------|------|
| `/oc_core` | 显示所有 Openclaw Core 命令帮助 |
| `/oc_core_about` | 关于 Openclaw Core 的详细介绍 |
| `/oc_demo` | 快速演示功能 |

### 功能标志系统

| 命令 | 说明 |
|------|------|
| `/oc_flags` | 查看所有功能标志状态 |
| `/oc_flags_enable &lt;flag&gt;` | 启用功能 |
| `/oc_flags_disable &lt;flag&gt;` | 禁用功能 |

### 权限系统

| 命令 | 说明 |
|------|------|
| `/oc_perms` | 查看当前权限规则 |
| `/oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt;` | 添加权限规则 |
| `/oc_perms_mode &lt;mode&gt;` | 设置权限模式 (default/plan/bypass/auto) |

### 任务系统

| 命令 | 说明 |
|------|------|
| `/oc_tasks` | 列出所有任务 |
| `/oc_task_create &lt;command&gt;` | 创建 Shell 任务 |

### 记忆系统

| 命令 | 说明 |
|------|------|
| `/oc_memory` | 列出记忆 |
| `/oc_memory_add &lt;content&gt;` | 添加记忆 |
| `/oc_memory_search &lt;query&gt;` | 搜索记忆 |

---

## 📝 使用示例

```
用户: /oc_demo
机器人: Openclaw Core 演示...

用户: /oc_flags
机器人: 功能标志状态...

用户: /oc_perms
机器人: 权限规则...

用户: /oc_memory_add 这是一条重要的记忆
机器人: ✅ 已添加记忆...
```

---

## 🦞 Openclaw Core 功能

### 已集成的功能

- ✅ **功能标志系统** - 灵活开关所有功能
- ✅ **权限系统** - 4 种权限模式
- ✅ **任务系统** - 后台任务管理
- ✅ **记忆系统** - 项目记忆管理

所有功能零风险，只添加新文件，不修改现有 Openclaw 文件！

---

## 🔍 故障排查

### 问题：插件无法加载

**症状**: 插件没有正常工作

**解决方案**:
1. 确认 `data/plugins/openclaw_core/` 目录存在
2. 检查 `main.py` 文件完整
3. 重启 AstrBot

---

## 📂 文件结构

```
data/plugins/openclaw_core/
├── main.py          # 插件主程序（所有功能包含在内）
├── config.json      # 配置文件
└── README.md        # 本说明文档
```

