#!/bin/bash

# OpenClaw 企业版停止脚本

echo "🦞 OpenClaw 企业版停止脚本"
echo "============================"

echo "停止所有服务..."
docker-compose down

echo "✅ 服务已停止"
