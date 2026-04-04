#!/bin/bash

# OpenClaw 企业版启动脚本

set -e

echo "🦞 OpenClaw 企业版部署脚本"
echo "============================"

echo "1. 检查环境..."

# 检查 Docker 是否已安装
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: Docker 未安装"
    echo "请先安装 Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查 Docker Compose 是否已安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: Docker Compose 未安装"
    echo "请先安装 Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# 检查 .env 文件是否存在
if [ ! -f ".env" ]; then
    echo "⚠️  .env 文件不存在，正在创建..."
    cp .env.example .env
    echo "✅ 已创建 .env 文件，请根据需要修改配置"
fi

echo "2. 构建镜像..."
docker-compose build

echo "3. 启动服务..."
docker-compose up -d

echo "4. 检查服务状态..."
docker-compose ps

echo ""
echo "✅ 部署完成！"
echo ""
echo "服务访问地址:"
echo "- Star Office UI: http://localhost:19000"
echo "- RAGFlow: http://localhost"
echo "- OpenClaw Gateway: http://localhost:18789"
echo ""
echo "使用以下命令管理服务:"
echo "- 停止服务: docker-compose down"
echo "- 查看日志: docker-compose logs -f"
echo "- 重启服务: docker-compose restart"
echo ""
echo "📚 详细文档: 企业版操作指南.md"
