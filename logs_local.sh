#!/bin/bash

# OpenClaw 企业版 - 查看日志脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

LOG_DIR="$PROJECT_DIR/logs"

if [ $# -eq 0 ]; then
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}OpenClaw 本地日志查看${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "用法："
    echo "  $0 [服务名] [选项]"
    echo ""
    echo "服务名："
    echo "  ui       - Star Office UI"
    echo "  core     - OpenClaw Core"
    echo "  crawler  - Auto Crawler"
    echo "  all      - 所有服务（默认）"
    echo ""
    echo "选项："
    echo "  -f       - 实时跟踪日志"
    echo "  -n N     - 显示最后 N 行（默认 50）"
    echo ""
    echo "示例："
    echo "  $0 ui              # 查看 UI 日志"
    echo "  $0 core -f         # 实时跟踪 Core 日志"
    echo "  $0 crawler -n 100  # 查看 Crawler 最后 100 行"
    echo ""
    exit 0
fi

SERVICE="all"
FOLLOW=false
LINES=50

while [[ $# -gt 0 ]]; do
    case $1 in
        ui|core|crawler|all)
            SERVICE="$1"
            shift
            ;;
        -f)
            FOLLOW=true
            shift
            ;;
        -n)
            LINES="$2"
            shift 2
            ;;
        *)
            echo -e "${RED}未知选项: $1${NC}"
            exit 1
            ;;
    esac
done

view_log() {
    local name=$1
    local log_file="$LOG_DIR/$name.log"

    echo -e "${YELLOW}----------------------------------------${NC}"
    echo -e "${YELLOW}$name${NC}"
    echo -e "${YELLOW}----------------------------------------${NC}"

    if [ ! -f "$log_file" ]; then
        echo -e "${RED}日志文件不存在: $log_file${NC}"
        echo ""
        return
    fi

    if $FOLLOW; then
        tail -n "$LINES" -f "$log_file"
    else
        tail -n "$LINES" "$log_file"
    fi
    echo ""
}

case $SERVICE in
    ui)
        view_log "star-office-ui"
        ;;
    core)
        view_log "openclaw-core"
        ;;
    crawler)
        view_log "auto-crawler"
        ;;
    all)
        view_log "star-office-ui"
        view_log "openclaw-core"
        view_log "auto-crawler"
        ;;
esac
