#!/usr/bin/env python3
"""
初始化配置文件
"""

import config

print("正在创建配置文件...")
config.create_default_config()
print("✅ 配置文件已创建！")
print()
print("生成的文件:")
print("  - config.json      主配置文件")
print("  - .env.example    环境变量模板")
print()
print("详细配置指南请查看: SETUP.md")
print()
