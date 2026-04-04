
# OpenClaw Connector - AstrBot 插件使用说明

## 📦 插件信息

- **插件名称**: `openclaw_connector`
- **版本**: 1.0.0
- **作者**: Dianchi
- **功能**: 连接 AstrBot 与 OpenClaw，通过 QQ 调用 OpenClaw 的能力

---

## 🚀 快速开始

### 1. 前置条件

确保以下服务正在运行：

- ✅ **OpenClaw Gateway**: 运行在 `http://127.0.0.1:18789`
- ✅ **AstrBot**: 已配置好 QQ 平台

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

### 核心命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `/oc &lt;消息&gt;` | 与 OpenClaw 对话 | `/oc 你好，请介绍一下自己` |
| `/oc_reset` | 重置对话会话 | `/oc_reset` |

### 配置命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `/oc_config` | 查看当前配置 | `/oc_config` |
| `/oc_set_url &lt;URL&gt;` | 设置 API 地址 | `/oc_set_url http://127.0.0.1:18789` |
| `/oc_set_token &lt;Token&gt;` | 设置 API Token | `/oc_set_token your_token_here` |

---

## 📝 使用示例

### 示例 1：简单对话

```
用户: /oc 你好
机器人: 💬 正在连接 OpenClaw...
机器人: 你好！我是 OpenClaw，有什么可以帮你的？
```

### 示例 2：连续对话（会话保持）

```
用户: /oc 我叫小明
机器人: 你好小明！很高兴认识你。

用户: /oc 我叫什么名字？
机器人: 你叫小明。
```

### 示例 3：重置会话

```
用户: /oc_reset
机器人: 🔄 会话已重置，下次对话将开启新会话

用户: /oc 我叫什么名字？
机器人: 抱歉，我没有之前的对话记录。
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

## 🔍 故障排查

### 问题 1：连接超时或失败

**症状**: `❌ 调用失败: Connection refused`

**解决方案**:
1. 确认 OpenClaw 网关正在运行
2. 检查 `api_url` 是否正确：`/oc_config`
3. 确认端口 18789 没有被防火墙阻止

### 问题 2：认证失败

**症状**: `❌ 调用失败: HTTP 401`

**解决方案**:
1. 检查 `api_token` 是否正确：`/oc_config`
2. 从 `openclaw.json` 中重新获取 token
3. 使用 `/oc_set_token` 更新 token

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
├── main.py          # 插件主程序
├── config.json      # 配置文件（自动生成）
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

