
# GitHub 快速部署指南

本指南说明如何将 OpenClaw 项目推送到 GitHub，并在新设备上快速克隆部署。

---

## 📦 第一步：推送到 GitHub

### 1. 初始化 Git 仓库

```bash
cd /Users/dianchi/Openclaw
git init
```

### 2. 添加文件到 Git

```bash
git add .
```

### 3. 创建首次提交

```bash
git commit -m "Initial commit: OpenClaw Enterprise Edition"
```

### 4. 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 创建一个新仓库（可以设为私有）
3. 不要初始化 README、.gitignore 或 LICENSE

### 5. 推送到 GitHub

```bash
git remote add origin https://github.com/&lt;你的用户名&gt;/&lt;仓库名&gt;.git
git branch -M main
git push -u origin main
```

---

## 🚀 第二步：在新设备上部署

### 1. 克隆仓库

```bash
git clone https://github.com/&lt;你的用户名&gt;/&lt;仓库名&gt;.git
cd Openclaw
```

### 2. 运行一键部署脚本

```bash
chmod +x deploy.sh
./deploy.sh
```

### 3. 编辑配置文件

脚本会提示你编辑以下文件，填入你的密钥：

- `.env` - 环境变量
- `data/cmd_config.json` - AstrBot 配置
- `openclaw.json` - OpenClaw 配置

### 4. 启动服务

```bash
# Docker 服务（已由 deploy.sh 启动）
docker-compose ps

# 启动 AstrBot
astrbot
```

---

## 📁 已创建的文件说明

| 文件 | 说明 |
|------|------|
| `.gitignore` | Git 忽略规则（排除敏感文件） |
| `README_DEPLOY.md` | 详细部署文档 |
| `deploy.sh` | 一键部署脚本 |
| `config_templates/` | 配置模板目录（不含密钥） |
| `config_templates/cmd_config.template.json` | AstrBot 配置模板 |
| `config_templates/openclaw.template.json` | OpenClaw 配置模板 |
| `GIT_GUIDE.md` | 本文档 |

---

## 🔐 安全注意事项

### ✅ 已被 Git 忽略（不提交）的文件：

- `.env` - 含 API 密钥
- `openclaw.json` - OpenClaw 配置
- `data/cmd_config.json` - AstrBot 配置
- `data/*.db` - 数据库文件
- `data/knowledge_base/` - 知识库数据
- `logs/` - 日志文件

### ✅ 使用模板文件：

所有配置都有对应的模板文件（`.template.json` 或 `.env.example`），这些会被提交到 Git。

---

## 🔄 日常使用

### 更新代码并推送

```bash
git add .
git commit -m "更新说明"
git push
```

### 在新设备上拉取最新代码

```bash
git pull
```

---

## 💡 提示

- 首次部署后，建议备份你的配置文件
- 可以为不同行业创建不同的分支（如 `feature/finance`、`feature/healthcare`）
- 使用 GitHub Releases 来管理版本

---

## 📞 需要帮助？

查看 `README_DEPLOY.md` 获取更多详细信息。

