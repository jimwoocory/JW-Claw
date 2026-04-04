#!/usr/bin/env python3
import os

def fix_bom_forced(file_path):
    """强制移除 BOM 标记，不管 JSON 格式如何"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        
        original_length = len(content)
        
        # 强制移除 BOM 标记
        if content.startswith(b'\xef\xbb\xbf'):
            print(f"强制移除 BOM: {file_path}")
            content = content[3:]  # 移除 BOM
        
        # 写回文件
        with open(file_path, 'wb') as f:
            f.write(content)
        
        print(f"已处理: {file_path} (从 {original_length} 字节到 {len(content)} 字节)")
        return True
    except Exception as e:
        print(f"处理文件失败 {file_path}: {e}")
        return False

if __name__ == "__main__":
    print("开始强制修复 BOM 问题...")
    
    # 处理特定的有问题的文件
    problem_files = [
        "/app/config/abconf_4b8957bf-4ed1-4e78-a702-aa6ea7ff2fb0.json",
        "/app/data/config/abconf_4b8957bf-4ed1-4e78-a702-aa6ea7ff2fb0.json",
    ]
    
    for file_path in problem_files:
        if os.path.exists(file_path):
            fix_bom_forced(file_path)
    
    print("完成强制修复!")
