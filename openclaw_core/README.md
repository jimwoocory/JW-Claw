# Openclaw Core

基于 Claude Code 架构的增强模块，为 Openclaw 提供核心功能。

## 功能特性

- 功能标志系统
- 统一工具工厂
- 权限系统
- 启动优化
- MCP 集成
- 任务系统
- 记忆系统增强

## 安装

```bash
pip install -e .
```

## 使用

```python
from openclaw_core import FEATURE_FLAGS, is_feature_enabled

if is_feature_enabled("RAGFLOW"):
    print("RAGFLOW 功能已启用")
```
