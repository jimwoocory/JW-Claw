# OpenClaw 企业版 - 本地运行指南

## 📋 概述

按照你的要求，我们保留 RAGFlow 在 Docker 中（不运行），将以下三个核心服务改为本地 Python 运行：

1. **Star Office UI** - 像素风格状态看板 (端口 19000)
2. **OpenClaw Core** - 核心增强模块 (端口 18789)
3. **Auto Crawler** - 自动爬虫系统

## 🚀 快速开始

### 1. 启动服务

```bash
./start_local.sh
```

这个脚本会：
- 自动检测并创建 Python 虚拟环境
- 安装各组件所需的依赖
- 启动三个服务并在后台运行
- 生成日志文件到 `logs/` 目录

### 2. 查看服务状态

```bash
./status_local.sh
```

### 3. 查看日志

```bash
# 查看所有服务日志
./logs_local.sh all

# 查看特定服务日志
./logs_local.sh ui       # Star Office UI
./logs_local.sh core     # OpenClaw Core
./logs_local.sh crawler  # Auto Crawler

# 实时跟踪日志
./logs_local.sh ui -f

# 查看最后 N 行
./logs_local.sh core -n 100
```

### 4. 停止服务

```bash
./stop_local.sh
```

## 🌐 服务访问地址

| 服务 | 地址 |
|------|------|
| Star Office UI | http://localhost:19000 |
| OpenClaw Gateway | http://localhost:18789 |

## 📁 目录结构

```
Openclaw/
├── start_local.sh      # 启动脚本
├── stop_local.sh       # 停止脚本
├── status_local.sh     # 状态检查脚本
├── logs_local.sh       # 日志查看脚本
├── logs/               # 日志目录（自动创建）
│   ├── star-office-ui.log
│   ├── openclaw-core.log
│   ├── auto-crawler.log
│   ├── star-office-ui.pid
│   ├── openclaw-core.pid
│   └── auto-crawler.pid
├── Star-Office-UI/
│   └── .venv/          # 虚拟环境（自动创建）
├── openclaw_core/
│   └── .venv/          # 虚拟环境（自动创建）
└── auto_crawler/
    └── .venv/          # 虚拟环境（自动创建）
```

## 🔧 环境变量

脚本会自动加载项目根目录下的 `.env` 文件。如果没有该文件，会使用默认配置。

## 💡 提示

- **首次运行**：脚本会自动创建虚拟环境并安装依赖，可能需要几分钟
- **后续运行**：虚拟环境已创建，启动会快很多
- **RAGFlow**：保留在 Docker 中，需要时可手动用 `docker-compose up ragflow` 启动
- **日志文件**：所有服务的日志都保存在 `logs/` 目录下，方便排查问题

## ⚠️ 注意事项

- 确保已安装 Python 3.10+
- 确保端口 19000 和 18789 未被占用
- 如遇到权限问题，可能需要调整脚本权限
