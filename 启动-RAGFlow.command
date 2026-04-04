#!/bin/zsh

# RAGFlow 启动脚本

cd "$HOME/Openclaw/ragflow/docker"

# 检查 Docker 是否运行
echo "[1/4] 检查 Docker 状态..."
if ! docker info &gt; /dev/null 2&gt;&amp;1; then
    echo "[2/4] Docker Desktop 未运行，正在启动..."
    open -a Docker
    
    echo "[3/4] 等待 Docker 启动..."
    for i in {1..60}; do
        if docker info &gt; /dev/null 2&gt;&amp;1; then
            echo "[3/4] Docker 已启动！"
            break
        fi
        sleep 2
    done
    
    if ! docker info &gt; /dev/null 2&gt;&amp;1; then
        echo ""
        echo "[ERROR] Docker 启动超时，请手动启动 Docker Desktop"
        echo ""
        echo "按任意键关闭窗口..."
        read -n 1 -s
        exit 1
    fi
else
    echo "[2/4] Docker 已在运行"
fi

echo ""
echo "[4/4] 正在启动 RAGFlow..."
docker compose up -d

if [ $? -eq 0 ]; then
    echo ""
    echo "[SUCCESS] RAGFlow 启动成功！"
    echo ""
    echo "访问地址：http://localhost"
    echo ""
    echo "容器状态："
    docker compose ps
else
    echo ""
    echo "[ERROR] 启动失败，请检查错误信息"
fi

echo ""
echo "按任意键关闭窗口..."
read -n 1 -s
