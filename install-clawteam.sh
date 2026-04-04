#!/bin/bash
set -e

echo "========================================"
echo "   ClawTeam for OpenClaw 安装脚本"
echo "========================================"
echo ""

# 检查 Python 3.10+
echo "[1/5] 检查 Python 版本..."
if command -v python3.10 &>/dev/null; then
    PYTHON_CMD=python3.10
elif command -v python3.11 &>/dev/null; then
    PYTHON_CMD=python3.11
elif command -v python3.12 &>/dev/null; then
    PYTHON_CMD=python3.12
else
    echo "错误: 需要 Python 3.10+，但未找到"
    echo "请安装: brew install python@3.12"
    exit 1
fi
echo "✓ 使用 $PYTHON_CMD"

# 检查 tmux
echo "[2/5] 检查 tmux..."
if ! command -v tmux &>/dev/null; then
    echo "错误: tmux 未安装"
    echo "请安装: brew install tmux"
    exit 1
fi
echo "✓ tmux 已安装"

# 安装 clawteam
echo "[3/5] 安装 clawteam..."
cd ClawTeam-OpenClaw
$PYTHON_CMD -m pip install --user --break-system-packages -e .
echo "✓ clawteam 已安装"

# 创建符号链接
echo "[4/5] 设置符号链接..."
mkdir -p ~/bin
CLAWTEAM_BIN=$($PYTHON_CMD -m pip show clawteam 2>/dev/null | grep -i '^Location:' | awk '{print $2}')
CLAWTEAM_BIN=$(dirname $(dirname "$CLAWTEAM_BIN"))/bin/clawteam
if [ -x "$CLAWTEAM_BIN" ]; then
    ln -sf "$CLAWTEAM_BIN" ~/bin/clawteam
    echo "✓ 符号链接已创建: ~/bin/clawteam"
else
    echo "警告: 找不到 clawteam 二进制文件"
fi

# 安装 skill
echo "[5/5] 安装 OpenClaw skill..."
mkdir -p ~/.openclaw/workspace/skills/clawteam
cp skills/openclaw/SKILL.md ~/.openclaw/workspace/skills/clawteam/SKILL.md
echo "✓ Skill 文件已安装"

echo ""
echo "========================================"
echo "   安装完成！"
echo "========================================"
echo ""
echo "接下来请执行:"
echo "  1. 确保 ~/bin 在你的 PATH 中"
echo "  2. 运行 'clawteam --help' 验证安装"
echo ""
