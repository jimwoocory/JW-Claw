
#!/bin/bash

# OpenClaw 企业版一键部署脚本
# 作者: OpenClaw Team
# 版本: v1.0

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  OpenClaw 企业版 - 一键部署${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查是否在正确目录
if [ ! -f "docker-compose.yml" ]; then
    echo -e "${RED}错误: 请在 OpenClaw 项目根目录运行此脚本${NC}"
    exit 1
fi

# 1. 检查系统依赖
echo -e "${YELLOW}[1/6] 检查系统依赖...${NC}"

# 检查 Docker
if ! command -v docker &amp;&gt; /dev/null; then
    echo -e "${RED}错误: Docker 未安装${NC}"
    echo "请先安装 Docker: https://docs.docker.com/get-docker/"
    exit 1
fi
echo -e "${GREEN}✓ Docker 已安装${NC}"

# 检查 Docker Compose
if ! command -v docker-compose &amp;&gt; /dev/null &amp;&amp; ! docker compose version &amp;&gt; /dev/null; then
    echo -e "${RED}错误: Docker Compose 未安装${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose 已安装${NC}"

# 检查 Python
if ! command -v python3 &amp;&gt; /dev/null; then
    echo -e "${RED}错误: Python3 未安装${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} 已安装${NC}"

# 检查 Git
if ! command -v git &amp;&gt; /dev/null; then
    echo -e "${YELLOW}⚠ Git 未安装（可选）${NC}"
else
    echo -e "${GREEN}✓ Git 已安装${NC}"
fi

echo ""

# 2. 创建目录结构
echo -e "${YELLOW}[2/6] 创建目录结构...${NC}"

mkdir -p data/knowledge_base
mkdir -p data/plugins
mkdir -p logs

echo -e "${GREEN}✓ 目录结构创建完成${NC}"
echo ""

# 3. 复制配置模板
echo -e "${YELLOW}[3/6] 配置文件设置...${NC}"

# 检查 config_templates 目录
if [ ! -d "config_templates" ]; then
    echo -e "${RED}错误: config_templates 目录不存在${NC}"
    exit 1
fi

# 复制配置模板（如果目标文件不存在）
if [ ! -f "data/cmd_config.json" ]; then
    cp config_templates/cmd_config.template.json data/cmd_config.json
    echo -e "${GREEN}✓ 创建 data/cmd_config.json${NC}"
else
    echo -e "${YELLOW}⚠ data/cmd_config.json 已存在，跳过${NC}"
fi

if [ ! -f "openclaw.json" ]; then
    cp config_templates/openclaw.template.json openclaw.json
    echo -e "${GREEN}✓ 创建 openclaw.json${NC}"
else
    echo -e "${YELLOW}⚠ openclaw.json 已存在，跳过${NC}"
fi

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ 创建 .env${NC}"
else
    echo -e "${YELLOW}⚠ .env 已存在，跳过${NC}"
fi

echo ""

# 4. 提示用户配置
echo -e "${YELLOW}[4/6] 配置提示${NC}"
echo ""
echo -e "${YELLOW}请编辑以下文件，填入你的配置：${NC}"
echo ""
echo "  1. .env - 环境变量和 API 密钥"
echo "  2. data/cmd_config.json - AstrBot 配置"
echo "  3. openclaw.json - OpenClaw 配置"
echo ""
read -p "配置完成后按 Enter 继续，或按 Ctrl+C 退出..."

echo ""

# 5. 拉取 Docker 镜像
echo -e "${YELLOW}[5/6] 拉取 Docker 镜像...${NC}"

if docker compose version &amp;&gt; /dev/null; then
    docker compose pull
else
    docker-compose pull
fi

echo -e "${GREEN}✓ Docker 镜像拉取完成${NC}"
echo ""

# 6. 启动服务
echo -e "${YELLOW}[6/6] 启动服务...${NC}"

if docker compose version &amp;&gt; /dev/null; then
    docker compose up -d
else
    docker-compose up -d
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  🎉 部署完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "服务访问地址："
echo "  🖥️  Star Office UI: http://localhost:19000"
echo "  📚  RAGFlow:        http://localhost:8080"
echo "  🤖  AstrBot 面板:   http://localhost:6185"
echo ""
echo "下一步操作："
echo "  1. 确认配置文件已正确填写"
echo "  2. 运行 'astrbot' 启动机器人"
echo "  3. 访问 RAGFlow 上传知识库"
echo ""
echo "查看详细文档：README_DEPLOY.md"
echo ""

