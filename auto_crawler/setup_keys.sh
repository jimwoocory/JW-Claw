#!/bin/bash
#
# 密钥安全存储脚本
# 将敏感信息存储到 macOS Keychain
#

set -e

SERVICE_NAME="OpenClaw-AutoCrawler"

echo "🔐 OpenClaw Auto Crawler - 密钥存储脚本"
echo "=========================================="
echo ""

# 检查是否为 macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ 此脚本仅支持 macOS 系统"
    exit 1
fi

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

ask_value() {
    local prompt="$1"
    local value=""
    read -p "$prompt" value
    echo "$value"
}

store_key() {
    local account="$1"
    local value="$2"

    if [ -z "$value" ]; then
        echo -e "${YELLOW}⚠️  跳过空白值: $account${NC}"
        return 1
    fi

    # 先尝试删除旧值
    security delete-generic-password -s "$SERVICE_NAME" -a "$account" 2>/dev/null || true

    # 存储新值
    if security add-generic-password -s "$SERVICE_NAME" -a "$account" -w "$value" -U 2>/dev/null; then
        echo -e "${GREEN}✅ 已存储: $account${NC}"
        return 0
    else
        echo -e "${RED}❌ 存储失败: $account${NC}"
        return 1
    fi
}

echo "请输入以下信息（直接回车跳过）："
echo ""

# RAGFlow API Key
echo -n "RAGFlow API Key: "
read -s RAGFLOW_KEY
echo ""
if [ -n "$RAGFLOW_KEY" ]; then
    store_key "RAGFLOW_API_KEY" "$RAGFLOW_KEY"
fi

# Tavily API Key
echo -n "Tavily API Key: "
read -s TAVILY_KEY
echo ""
if [ -n "$TAVILY_KEY" ]; then
    store_key "TAVILY_API_KEY" "$TAVILY_KEY"
fi

echo ""
echo "----------------------------------------"
echo "知识库 ID 配置（从 RAGFlow Web UI 获取）"
echo ""

# 竞品知识库
echo -n "竞品动态知识库 ID (compete): "
read KB_COMPETE
[ -n "$KB_COMPETE" ] && store_key "KB_ID_COMPETE" "$KB_COMPETE"

# 行业知识库
echo -n "行业资讯知识库 ID (industry): "
read KB_INDUSTRY
[ -n "$KB_INDUSTRY" ] && store_key "KB_ID_INDUSTRY" "$KB_INDUSTRY"

# 热点知识库
echo -n "热点追踪知识库 ID (hotspot): "
read KB_HOTSPOT
[ -n "$KB_HOTSPOT" ] && store_key "KB_ID_HOTSPOT" "$KB_HOTSPOT"

# 社媒知识库
echo -n "社交舆情知识库 ID (social): "
read KB_SOCIAL
[ -n "$KB_SOCIAL" ] && store_key "KB_ID_SOCIAL" "$KB_SOCIAL"

# 案例知识库
echo -n "成功案例知识库 ID (case): "
read KB_CASE
[ -n "$KB_CASE" ] && store_key "KB_ID_CASE" "$KB_CASE"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ 密钥存储完成！${NC}"
echo ""
echo "验证已存储的密钥："
echo ""

# 验证读取
security find-generic-password -s "$SERVICE_NAME" -a "RAGFLOW_API_KEY" -w 2>/dev/null && echo "RAGFlow API Key: ✅" || echo "RAGFlow API Key: ❌ 未配置"
security find-generic-password -s "$SERVICE_NAME" -a "TAVILY_API_KEY" -w 2>/dev/null && echo "Tavily API Key: ✅" || echo "Tavily API Key: ⚠️ 未配置（可跳过）"
security find-generic-password -s "$SERVICE_NAME" -a "KB_ID_COMPETE" -w 2>/dev/null && echo "竞品知识库 ID: ✅" || echo "竞品知识库 ID: ❌ 未配置"

echo ""
echo "配置完成！可以运行 python main.py --once 测试"
