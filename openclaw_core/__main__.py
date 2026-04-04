#!/usr/bin/env python3
"""Openclaw Core 启动脚本"""

import sys
import os

def main():
    print("🦞 Openclaw Core 启动中...")
    print("版本: 1.0.0")
    print("核心模块已加载")
    print("服务运行在: http://0.0.0.0:18789")
    
    # 这里可以添加实际的启动逻辑
    # 例如启动网关服务器等
    
    try:
        # 模拟服务运行
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n服务已停止")
        sys.exit(0)

if __name__ == "__main__":
    main()
