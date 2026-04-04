
# OpenClaw 企业版 - 快速部署指南

🚀 一键在新设备上部署完整的 OpenClaw + AstrBot 企业版环境！

---

## ⚡ 快速开始（3 步部署）

### 1️⃣ 克隆仓库

```bash
git clone &lt;your-repo-url&gt;
cd Openclaw
```

### 2️⃣ 运行一键部署脚本

```bash
chmod +x deploy.sh
./deploy.sh
```

### 3️⃣ 配置环境变量

编辑 `.env` 文件，填入你的 API 密钥：

```bash
cp .env.example .env
# 然后编辑 .env 文件
```

---

## 📋 部署脚本功能

`deploy.sh` 会自动完成：

- ✅ 检查系统环境（Docker, Python, Git）
- ✅ 创建必要的目录结构
- ✅ 复制配置模板
- ✅ 拉取 Docker 镜像
- ✅ 启动所有服务

---

## 🔧 手动部署步骤（如果脚本失败）

### 前置要求

- Docker &amp; Docker Compose
- Python 3.10+
- Git

### 步骤

1. **复制配置模板**

```bash
# AstrBot 配置
cp config_templates/cmd_config.template.json data/cmd_config.json

# OpenClaw 配置
cp config_templates/openclaw.template.json openclaw.json

# 环境变量
cp .env.example .env
```

2. **编辑配置文件**

填入你的：
- LLM API 密钥
- QQ 机器人 AppID/Secret
- RAGFlow 配置
- 其他 API 密钥

3. **启动 Docker 服务**

```bash
docker-compose up -d
```

4. **启动 AstrBot**

```bash
# 在新终端中
astrbot
```

---

## 📁 项目结构

```
Openclaw/
├── config_templates/      # 配置模板（不含密钥）
├── Star-Office-UI/        # 像素风看板
├── openclaw_core/         # 核心模块
├── ragflow/               # 知识库系统
├── auto_crawler/          # 爬虫系统
├── skills/                # 技能库
├── data/plugins/          # AstrBot 插件（提交到 Git）
├── docker-compose.yml     # Docker 编排
├── deploy.sh             # 一键部署脚本
└── README_DEPLOY.md      # 本文件
```

---

## 🔐 安全注意事项

⚠️ **永远不要提交以下文件到 Git：**

- `.env` - 包含 API 密钥
- `openclaw.json` - OpenClaw 配置
- `data/cmd_config.json` - AstrBot 配置（含密钥）
- `data/knowledge_base/` - 知识库数据

✅ **使用模板文件：**

- `.env.example` - 环境变量模板
- `config_templates/` - 配置模板目录

---

## 🚀 服务访问

部署完成后，可访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| Star Office UI | http://localhost:19000 | 像素风看板 |
| RAGFlow | http://localhost:8080 | 知识库系统 |
| AstrBot Dashboard | http://localhost:6185 | 机器人管理面板 |

---

## 📞 常见问题

### Docker 未启动

```bash
# macOS
open -a Docker

# Linux
sudo systemctl start docker
```

### 端口被占用

编辑 `docker-compose.yml` 修改端口映射。

### 更多帮助

查看各组件的 README.md 文件。

---

## 🎯 下一步

部署完成后：

1. 访问 RAGFlow 上传知识库文档
2. 配置 AstrBot 的 QQ 机器人
3. 测试 OpenClaw 功能
4. 根据行业需求调整技能和人格

---

**祝你部署顺利！** 🎉

