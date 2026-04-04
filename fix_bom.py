#!/usr/bin/env python3
import os
import json

def fix_bom(file_path):
    """移除 JSON 文件中的 BOM 标记"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        
        # 检查是否有 BOM 标记
        if content.startswith(b'\xef\xbb\xbf'):
            print(f"发现 BOM 标记: {file_path}")
            content = content[3:]  # 移除 BOM
        
        # 验证 JSON 格式
        try:
            json.loads(content.decode('utf-8'))
        except Exception as e:
            print(f"处理 {file_path} 时的错误: {e}")
            # 即使 JSON 解析有问题，也尝试写回（可能只是 BOM 问题）
            pass
        
        # 写回文件
        with open(file_path, 'wb') as f:
            f.write(content)
        
        print(f"已处理: {file_path}")
        return True
    except Exception as e:
        print(f"处理文件失败 {file_path}: {e}")
        return False

def process_directory(directory):
    """处理目录下所有 JSON 文件"""
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                fix_bom(file_path)

if __name__ == "__main__":
    print("开始修复 BOM 问题...")
    
    # 优先处理 Docker 容器内的 /app 目录
    app_dir = "/app"
    if os.path.exists(app_dir):
        print(f"处理目录: {app_dir}")
        process_directory(app_dir)
    else:
        # 如果不在 Docker 容器中，尝试处理本地 data 目录
        data_dir = "/Users/dianchi/Openclaw/data"
        if os.path.exists(data_dir):
            print(f"处理目录: {data_dir}")
            process_directory(data_dir)
    
    print("完成!")
