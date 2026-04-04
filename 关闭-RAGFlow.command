#!/bin/zsh

# RAGFlow 关闭脚本

cd "$HOME/Openclaw/ragflow/docker"

# 检查 Docker 是否运行
echo "[1/2] 检查 Docker 状态..."
if ! docker info &gt; /dev/null 2&gt;&amp;1; then
    echo "[INFO] Docker Desktop 未运行，无需关闭 RAGFlow"
    echo ""
    echo "按任意键关闭窗口..."
    read -n 1 -s
    exit 0
else
    echo "[1/2] Docker 正在运行"
fi

echo ""
echo "[2/2] 正在关闭 RAGFlow..."
docker compose down

if [ $? -eq 0 ]; then
    echo ""
    echo "[SUCCESS] RAGFlow 已关闭！"
    echo ""
    echo "容器状态："
    docker compose ps
else
    echo ""
    echo "[ERROR] 关闭失败，请检查错误信息"
fi

echo ""
echo "按任意键关闭窗口..."
read -n 1 -s
