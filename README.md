
# OpenClaw 企业版

一个强大的 AI 协作平台，集成 OpenClaw、AstrBot、RAGFlow 等组件，提供完整的企业级 AI 解决方案。

---

## ✨ 特性

- 🤖 **OpenClaw 核心** - 基于 Claude Code 的增强 AI 助手
- 🐙 **ClawTeam** - 多 Agent 协作系统
- 🏢 **Star-Office-UI** - 像素风格 AI 办公室可视化
- 📚 **RAGFlow** - 企业级知识库系统
- 🤖 **AstrBot** - QQ/微信/飞书等多平台机器人
- 🔧 **自动爬虫** - 定时爬取和上传内容
- 🛠️ **Skills 库** - 多个专业领域技能

---

## 🚀 快速开始（3 步部署）

### 1️⃣ 克隆仓库

```bash
git clone https://github.com/jimwoocory/JW-Claw.git
cd JW-Claw
```

### 2️⃣ 运行一键部署脚本

```bash
chmod +x deploy.sh
./deploy.sh
```

### 3️⃣ 配置并启动

编辑配置文件填入你的 API 密钥，然后：

```bash
# 启动 Docker 服务
docker-compose up -d

# 启动 AstrBot
astrbot
```

---

## 📋 服务访问

部署完成后，可访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| Star Office UI | http://localhost:19000 | 像素风办公室看板 |
| RAGFlow | http://localhost:8080 | 知识库系统 |
| AstrBot Dashboard | http://localhost:6185 | 机器人管理面板 |

---

## 📁 项目结构

```
Openclaw/
├── ClawTeam-OpenClaw/      # 多 Agent 协作系统
├── Star-Office-UI/          # 像素风办公室 UI
├── auto_crawler/            # 自动爬虫系统
├── openclaw_core/           # 核心增强模块
├── ragflow/                 # 企业级知识库
├── skills/                  # 专业技能库
├── config_templates/        # 配置模板
├── data/plugins/            # AstrBot 插件
├── deploy.sh                # 一键部署脚本
├── docker-compose.yml       # Docker 编排
├── Dockerfile.astrbot       # AstrBot Dockerfile
├── README_DEPLOY.md         # 详细部署文档
└── GIT_GUIDE.md             # GitHub 使用指南
```

---

## 🔧 配置说明

所有配置模板位于 `config_templates/` 目录：

- `config_templates/openclaw.template.json` - OpenClaw 配置
- `config_templates/cmd_config.template.json` - AstrBot 配置
- `.env.example` - 环境变量模板

部署时，`deploy.sh` 会自动将模板复制为实际配置文件，你只需填入密钥即可。

---

## 📖 文档

- [快速部署指南](README_DEPLOY.md) - 详细的部署步骤
- [GitHub 使用指南](GIT_GUIDE.md) - Git 和 GitHub 相关操作
- 各组件目录下的 README.md - 组件详细说明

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

## 🎯 行业定制

这个平台是通用的 AI 协作框架，可以轻松适配不同行业：

- 🏢 **金融** - 上传金融文档，配置金融分析技能
- 🏥 **医疗** - 上传医疗资料，配置医疗咨询技能
- 🏫 **教育** - 上传教材，配置教学辅导技能
- 🏭 **制造** - 上传技术文档，配置工程支持技能

只需：
1. 在 RAGFlow 中上传行业文档
2. 开发或配置行业特定技能
3. 调整人格设定

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

请参考各组件目录下的 LICENSE 文件。

---

## 📞 支持

如有问题，请查看：
1. [README_DEPLOY.md](README_DEPLOY.md) - 部署文档
2. 各组件的 README.md
3. 提交 Issue

---

**OpenClaw 企业版 - 让 AI 协作更简单！** 🎉

