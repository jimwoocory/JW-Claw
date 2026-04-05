#!/bin/bash

# OpenClaw 企业版 - 本地停止脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}停止 OpenClaw 本地服务...${NC}"
echo -e "${YELLOW}========================================${NC}"
echo ""

stop_service() {
    local name=$1
    local pid_file="$PROJECT_DIR/logs/$name.pid"
    local pattern=$2

    if [ -f "$pid_file" ]; then
        PID=$(cat "$pid_file" 2>/dev/null)
        if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
            echo -e "${YELLOW}停止 ${name} (PID: $PID)...${NC}"
            kill "$PID" 2>/dev/null
            sleep 1
            if kill -0 "$PID" 2>/dev/null; then
                echo -e "${YELLOW}强制停止 ${name}...${NC}"
                kill -9 "$PID" 2>/dev/null
            fi
            echo -e "${GREEN}✅ ${name} 已停止${NC}"
        fi
        rm -f "$pid_file"
    fi

    # 兜底：通过进程名停止
    PIDS=$(pgrep -f "$pattern" 2>/dev/null || true)
    if [ -n "$PIDS" ]; then
        echo -e "${YELLOW}清理残留进程...${NC}"
        kill $PIDS 2>/dev/null || true
        sleep 1
        kill -9 $PIDS 2>/dev/null || true
    fi
}

stop_service "star-office-ui" "Star-Office-UI/backend/app.py"
stop_service "openclaw-core" "openclaw_core/__main__.py"
stop_service "auto-crawler" "auto_crawler/main.py"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ 所有服务已停止${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
