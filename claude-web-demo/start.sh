
#!/bin/bash
cd "$(dirname "$0")"
echo "🦞 Claude Code Web Demo"
echo "============================="
echo ""
echo "安装依赖..."
pip3 install -r requirements.txt
echo ""
echo "启动服务器..."
echo "访问: http://localhost:5000"
echo ""
python3 app.py

