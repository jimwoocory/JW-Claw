
# OpenCLI - AstrBot 插件使用说明

## 📦 插件信息

- **插件名称**: `opencli`
- **版本**: 1.0.0
- **作者**: OpenClaw Team
- **功能**: 集成 OpenCLI 命令到 AstrBot

---

## 🚀 快速开始

### 前置条件

1. **安装 OpenCLI**
   ```bash
   npm install -g @jackwener/opencli
   ```

2. **验证安装**
   ```bash
   opencli --version
   opencli doctor
   ```

### 安装插件

插件目录已创建在：
```
/Users/dianchi/Openclaw/data/plugins/opencli/
```

### 加载插件

重启 AstrBot，插件会自动加载。

---

## 💬 命令列表

| 命令 | 说明 |
|------|------|
| `/ocli` | 显示 OpenCLI 命令帮助 |
| `/ocli_about` | 关于 OpenCLI 的详细介绍 |
| `/ocli_list` | 列出所有可用的 OpenCLI 命令 |
| `/ocli &lt;command&gt;` | 执行任意 OpenCLI 命令 |
| `/ocli_hn &lt;limit&gt;` | 查看 Hacker News 热门话题 |
| `/ocli_google &lt;query&gt;` | Google 搜索 |
| `/ocli_wiki &lt;query&gt;` | Wikipedia 搜索 |
| `/ocli_news &lt;limit&gt;` | 查看 Google News 头条 |
| `/ocli_imdb_top` | 查看 IMDb Top 250 |
| `/ocli_spotify_play &lt;query&gt;` | 播放 Spotify 音乐 |
| `/ocli_spotify_status` | 查看 Spotify 播放状态 |

---

## 📝 使用示例

```
用户: /ocli_hn 5
机器人: 📰 Hacker News 热门话题 (5条)...

用户: /ocli_wiki Python
机器人: 📚 Wikipedia 搜索结果...

用户: /ocli_google AI
机器人: 🔍 Google 搜索: AI...

用户: /ocli hackernews top --limit 3
机器人: 执行 OpenCLI 命令: hackernews top --limit 3...
```

---

## 🦞 OpenCLI 功能

### 支持的公共 API 命令（无需浏览器）

| 网站 | 可用命令 |
|------|----------|
| Hacker News | `top`, `best`, `new`, `ask`, `show`, `jobs`, `search`, `user` |
| Google | `search`, `news`, `trends`, `suggest` |
| Wikipedia | `search`, `summary`, `random`, `trending` |
| IMDb | `search`, `title`, `person`, `top`, `trending`, `reviews` |
| Stack Overflow | `search`, `hot`, `unanswered`, `bounties` |
| Spotify | `play`, `pause`, `next`, `prev`, `search`, `volume`, `status` |
| 更多... | 430+ 内置命令 |

### 需要浏览器扩展的命令

- 小红书、哔哩哔哩、知乎、微博、Twitter/X、Reddit 等
- 需要安装 OpenCLI Browser Bridge 扩展

---

## 🔧 配置

### 环境变量

可以在 `.env` 文件中配置：

```bash
# OpenCLI 配置
OPENCLI_ENABLED=true
OPENCLI_DEFAULT_LIMIT=5
```

---

## 🔍 故障排查

### 问题 1：OpenCLI 未安装

**症状**: `⚠️ OpenCLI 未安装，请先运行: npm install -g @jackwener/opencli`

**解决方案**:
```bash
npm install -g @jackwener/opencli
opencli --version
```

### 问题 2：OpenCLI Daemon 未运行

**症状**: `⚠️ OpenCLI Daemon 未运行，请运行: opencli daemon start`

**解决方案**:
```bash
opencli doctor
opencli daemon status
```

---

## 📂 文件结构

```
data/plugins/opencli/
├── main.py          # 插件主程序
├── config.json      # 配置文件
└── README.md        # 本说明文档
```

