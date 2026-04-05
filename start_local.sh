#!/bin/bash

# OpenClaw 企业版 - 本地启动脚本
# 启动三个核心服务：Star Office UI、OpenClaw Core、Auto Crawler

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🦞 OpenClaw 企业版 - 本地启动${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 错误: Python3 未安装${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
echo -e "${GREEN}✅ Python 版本: ${PYTHON_VERSION}${NC}"

# 加载环境变量
if [ -f "$PROJECT_DIR/.env" ]; then
    echo -e "${GREEN}✅ 加载环境变量${NC}"
    export $(grep -v '^#' "$PROJECT_DIR/.env" | xargs)
else
    echo -e "${YELLOW}⚠️  .env 文件不存在，使用默认配置${NC}"
fi

# 创建日志目录
mkdir -p "$PROJECT_DIR/logs"

# 函数：检查并创建虚拟环境
setup_venv() {
    local dir=$1
    local name=$2
    local requirements=$3

    echo ""
    echo -e "${YELLOW}----------------------------------------${NC}"
    echo -e "${YELLOW}设置 ${name}...${NC}"
    echo -e "${YELLOW}----------------------------------------${NC}"

    cd "$PROJECT_DIR/$dir"

    if [ ! -d ".venv" ]; then
        echo -e "${GREEN}创建虚拟环境...${NC}"
        python3 -m venv .venv
    fi

    source .venv/bin/activate

    echo -e "${GREEN}安装依赖...${NC}"
    if [ -f "$requirements" ]; then
        pip install --upgrade pip -q
        pip install -r "$requirements" -q
    elif [ -f "pyproject.toml" ] && [ "$name" != "OpenClaw Core" ]; then
        pip install --upgrade pip -q
        if command -v uv &> /dev/null; then
            uv pip install -e . -q || true
        else
            pip install -e . -q || true
        fi
    else
        echo -e "${YELLOW}跳过依赖安装（无 requirements.txt）${NC}"
    fi

    echo -e "${GREEN}✅ ${name} 环境就绪${NC}"

    deactivate
    cd "$PROJECT_DIR"
}

# 设置各个组件的虚拟环境
setup_venv "Star-Office-UI" "Star Office UI" "backend/requirements.txt"
setup_venv "openclaw_core" "OpenClaw Core" "none.txt"
setup_venv "auto_crawler" "Auto Crawler" "requirements.txt"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}启动服务...${NC}"
echo -e "${GREEN}========================================${NC}"

# 停止已有的进程
pkill -f "Star-Office-UI/backend/app.py" 2>/dev/null || true
pkill -f "openclaw_core/__main__.py" 2>/dev/null || true
pkill -f "auto_crawler/main.py" 2>/dev/null || true

sleep 1

# 启动 Star Office UI
echo ""
echo -e "${GREEN}启动 Star Office UI (端口 19000)...${NC}"
cd "$PROJECT_DIR/Star-Office-UI"
source .venv/bin/activate
nohup python backend/app.py > "$PROJECT_DIR/logs/star-office-ui.log" 2>&1 &
STAR_UI_PID=$!
echo $STAR_UI_PID > "$PROJECT_DIR/logs/star-office-ui.pid"
deactivate
cd "$PROJECT_DIR"
echo -e "${GREEN}✅ Star Office UI 已启动 (PID: $STAR_UI_PID)${NC}"

# 启动 OpenClaw Core
echo ""
echo -e "${GREEN}启动 OpenClaw Core (端口 18789)...${NC}"
cd "$PROJECT_DIR/openclaw_core"
source .venv/bin/activate
nohup python __main__.py > "$PROJECT_DIR/logs/openclaw-core.log" 2>&1 &
OPENCLAW_PID=$!
echo $OPENCLAW_PID > "$PROJECT_DIR/logs/openclaw-core.pid"
deactivate
cd "$PROJECT_DIR"
echo -e "${GREEN}✅ OpenClaw Core 已启动 (PID: $OPENCLAW_PID)${NC}"

# 启动 Auto Crawler
echo ""
echo -e "${GREEN}启动 Auto Crawler...${NC}"
cd "$PROJECT_DIR/auto_crawler"
source .venv/bin/activate
nohup python main.py > "$PROJECT_DIR/logs/auto-crawler.log" 2>&1 &
CRAWLER_PID=$!
echo $CRAWLER_PID > "$PROJECT_DIR/logs/auto-crawler.pid"
deactivate
cd "$PROJECT_DIR"
echo -e "${GREEN}✅ Auto Crawler 已启动 (PID: $CRAWLER_PID)${NC}"

sleep 2

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ 所有服务已启动！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "服务访问地址："
echo -e "  ${GREEN}Star Office UI:${NC} http://localhost:19000"
echo -e "  ${GREEN}OpenClaw Gateway:${NC} http://localhost:18789"
echo ""
echo -e "日志文件："
echo -e "  ${YELLOW}Star Office UI:${NC} $PROJECT_DIR/logs/star-office-ui.log"
echo -e "  ${YELLOW}OpenClaw Core:${NC} $PROJECT_DIR/logs/openclaw-core.log"
echo -e "  ${YELLOW}Auto Crawler:${NC} $PROJECT_DIR/logs/auto-crawler.log"
echo ""
echo -e "管理命令："
echo -e "  ${YELLOW}查看状态:${NC} ./status_local.sh"
echo -e "  ${YELLOW}查看日志:${NC} ./logs_local.sh"
echo -e "  ${YELLOW}停止服务:${NC} ./stop_local.sh"
echo ""
echo -e "💡 提示：RAGFlow 保留在 Docker 中，需要时可手动启动"
echo ""
