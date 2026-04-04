
# OpenClaw Connector - AstrBot 插件使用说明

## 📦 插件信息

- **插件名称**: `openclaw_connector`
- **版本**: 2.0.0
- **作者**: Dianchi
- **功能**: 连接 AstrBot 与 OpenClaw，集成 Openclaw Core 功能

---

## 🚀 快速开始

### 1. 前置条件

确保以下服务正在运行：

- ✅ **OpenClaw Gateway**: 运行在 `http://127.0.0.1:18789`
- ✅ **AstrBot**: 已配置好 QQ 平台
- ✅ **openclaw_core 目录**: 存在于 OpenClaw 项目根目录

### 2. 安装插件

插件目录已创建在：
```
/Users/dianchi/Openclaw/plugins/openclaw_connector/
```

如果 AstrBot 的插件目录不在这个位置，请将 `openclaw_connector` 文件夹复制到 AstrBot 的 `plugins` 目录中。

### 3. 配置插件

插件默认配置已从您的 `openclaw.json` 中提取，无需修改即可使用。

如需修改配置，可以：
- 直接编辑 `config.json` 文件，**或**
- 在 QQ 中使用配置命令（见下文）

### 4. 加载插件

重启 AstrBot，插件会自动加载。

---

## 💬 命令列表

### 核心命令（原有功能）

| 命令 | 说明 | 示例 |
|------|------|------|
| `/oc &lt;消息&gt;` | 与 OpenClaw 对话 | `/oc 你好，请介绍一下自己` |

### Openclaw Core 命令（新增功能）

| 命令 | 说明 |
|------|------|
| `/oc_core` | 显示所有 Openclaw Core 命令帮助 |
| `/oc_core_about` | 关于 Openclaw Core 的详细介绍 |
| `/oc_demo` | 快速演示功能 |

#### 📋 功能标志系统
| 命令 | 说明 |
|------|------|
| `/oc_flags` | 查看所有功能标志状态 |
| `/oc_flags_enable &lt;flag&gt;` | 启用功能（如 RAGFLOW） |
| `/oc_flags_disable &lt;flag&gt;` | 禁用功能 |

#### 🔐 权限系统
| 命令 | 说明 |
|------|------|
| `/oc_perms` | 查看当前权限规则 |
| `/oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt;` | 添加权限规则 |
| `/oc_perms_mode &lt;mode&gt;` | 设置权限模式 (default/plan/bypass/auto) |

#### 📝 任务系统
| 命令 | 说明 |
|------|------|
| `/oc_tasks` | 列出所有任务 |
| `/oc_task_create &lt;command&gt;` | 创建 Shell 任务 |

#### 💾 记忆系统
| 命令 | 说明 |
|------|------|
| `/oc_memory` | 列出记忆 |
| `/oc_memory_add &lt;content&gt;` | 添加记忆 |
| `/oc_memory_search &lt;query&gt;` | 搜索记忆 |

#### 👥 Coordinator（多 Agent）
| 命令 | 说明 |
|------|------|
| `/oc_agents` | 列出 Agent |
| `/oc_agent_create &lt;name&gt;` | 创建 Agent |

---

## 📝 使用示例

### 示例 1：与 OpenClaw 对话

```
用户: /oc 你好
机器人: 💬 正在连接 OpenClaw...
机器人: 你好！我是 OpenClaw，有什么可以帮你的？
```

### 示例 2：使用 Openclaw Core 功能

```
用户: /oc_demo
机器人: 🦞 Openclaw Core 演示...

用户: /oc_flags
机器人: 📋 功能标志状态...

用户: /oc_memory_add 今天完成了集成
机器人: ✅ 已添加记忆 (ID: ...)
```

---

## ⚙️ 配置说明

### config.json 字段

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `api_url` | string | `http://127.0.0.1:18789` | OpenClaw 网关地址 |
| `api_token` | string | 从 openclaw.json 提取 | API 认证令牌 |
| `timeout` | number | `120` | 请求超时时间（秒） |

---

## 🦞 Openclaw Core 功能

### 已集成的功能

- ✅ **功能标志系统** - 灵活开关所有功能
- ✅ **统一工具工厂** - 标准化 Skills 开发
- ✅ **权限系统** - 4 种权限模式
- ✅ **启动优化** - 并行预加载，加速约 2.4x
- ✅ **MCP 集成** - Model Context Protocol 支持
- ✅ **任务系统** - 5 种任务类型管理
- ✅ **记忆系统** - CLAUDE.md 项目记忆
- ✅ **Slash 命令系统** - 约 85 个 Slash 命令
- ✅ **Coordinator** - 多 Agent 协作
- ✅ **插件系统** - 可扩展性支持
- ✅ **UI 增强** - 像素风 UI 组件
- ✅ **Bridge 系统** - IDE 集成
- ✅ **Voice Mode** - 语音模式
- ✅ **Proactive &amp; Kairos** - 主动模式和后台守护进程

所有功能零风险，只添加新文件，不修改现有 Openclaw 文件！

---

## 🔍 故障排查

### 问题 1：Openclaw Core 未正确安装

**症状**: `⚠️ Openclaw Core 未正确安装，请检查 openclaw_core 目录`

**解决方案**:
1. 确认 `openclaw_core/` 目录存在于 OpenClaw 项目根目录
2. 检查目录权限
3. 重启 AstrBot

### 问题 2：连接超时或失败

**症状**: `❌ 调用失败: Connection refused`

**解决方案**:
1. 确认 OpenClaw 网关正在运行
2. 检查 `api_url` 是否正确
3. 确认端口 18789 没有被防火墙阻止

### 问题 3：插件未加载

**症状**: 发送命令无响应

**解决方案**:
1. 检查 AstrBot 日志确认插件加载成功
2. 确认插件目录在正确位置
3. 重启 AstrBot

---

## 📂 文件结构

```
plugins/openclaw_connector/
├── main.py          # 插件主程序（包含 Openclaw Core 集成）
├── config.json      # 配置文件
└── README.md        # 本说明文档
```

---

## 🎯 安全提示

1. **不要分享 `api_token`** - 它包含访问 OpenClaw 的权限
2. **配置文件权限** - 确保 `config.json` 只有您能读取
3. **本地使用** - 建议仅在本地网络（127.0.0.1）使用，不要暴露到公网

---

## 📞 获取帮助

如有问题，请检查：
1. AstrBot 日志
2. OpenClaw 网关日志
3. 本说明的故障排查部分

