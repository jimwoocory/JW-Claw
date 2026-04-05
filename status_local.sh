#!/bin/bash

# OpenClaw 企业版 - 本地状态检查脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}OpenClaw 本地服务状态${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

check_service() {
    local name=$1
    local port=$2
    local pid_file="$PROJECT_DIR/logs/$name.pid"
    local log_file="$PROJECT_DIR/logs/$name.log"

    echo -e "${YELLOW}${name}:${NC}"

    # 检查 PID 文件
    if [ -f "$pid_file" ]; then
        PID=$(cat "$pid_file" 2>/dev/null)
        if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
            echo -e "  ${GREEN}● 运行中${NC} (PID: $PID)"
        else
            echo -e "  ${RED}● 已停止${NC} (PID 文件存在但进程不存在)"
        fi
    else
        echo -e "  ${RED}● 未运行${NC}"
    fi

    # 检查端口
    if [ -n "$port" ]; then
        if command -v lsof &> /dev/null; then
            if lsof -ti:"$port" >/dev/null 2>&1; then
                echo -e "  ${GREEN}✓ 端口 $port 已监听${NC}"
            else
                echo -e "  ${RED}✗ 端口 $port 未监听${NC}"
            fi
        fi
    fi

    # 检查日志文件
    if [ -f "$log_file" ]; then
        LOG_SIZE=$(wc -l < "$log_file" 2>/dev/null || echo 0)
        echo -e "  📝 日志: $log_file ($LOG_SIZE 行)"
    fi

    echo ""
}

check_service "star-office-ui" "19000"
check_service "openclaw-core" "18789"
check_service "auto-crawler" ""

echo -e "${GREEN}========================================${NC}"
echo -e "访问地址："
echo -e "  Star Office UI: http://localhost:19000"
echo -e "  OpenClaw Gateway: http://localhost:18789"
echo -e "${GREEN}========================================${NC}"
echo ""
