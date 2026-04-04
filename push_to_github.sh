
#!/bin/bash

echo "========================================"
echo "  推送到 GitHub"
echo "========================================"
echo ""

cd /Users/dianchi/Openclaw

echo "[1/6] 初始化 Git 仓库..."
git init
echo "✓ 完成"
echo ""

echo "[2/6] 添加文件到 Git..."
git add .
echo "✓ 完成"
echo ""

echo "[3/6] 创建提交..."
git commit -m "Initial commit: OpenClaw Enterprise Edition"
echo "✓ 完成"
echo ""

echo "[4/6] 添加远程仓库..."
git remote add origin https://github.com/jimwoocory/JW-Claw.git
echo "✓ 完成"
echo ""

echo "[5/6] 重命名分支为 main..."
git branch -M main
echo "✓ 完成"
echo ""

echo "[6/6] 推送到 GitHub..."
echo "请在浏览器中完成认证后继续..."
git push -u origin main

echo ""
echo "========================================"
echo "  ✓ 推送完成！"
echo "========================================"

