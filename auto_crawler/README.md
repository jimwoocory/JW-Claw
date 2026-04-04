# Auto Crawler for RAGFlow

企业营销知识库自动抓取工具 - 定时从网络搜集内容并上传到 RAGFlow 本地知识库

## 功能特性

- 支持 Tavily API 搜索（推荐）
- 支持 DuckDuckGo 备选搜索
- 定时任务调度（每日多个时间点）
- 自动去重（避免重复抓取）
- 批量上传到 RAGFlow 知识库
- 完整的日志记录

## 文件结构

```
auto_crawler/
├── config.py          # 配置文件
├── searcher.py        # 搜索模块
├── uploader.py        # 上传模块
├── main.py            # 主程序
├── requirements.txt   # 依赖
├── README.md          # 说明文档
└── logs/             # 日志目录
```

## 安装

### 1. 安装依赖

```bash
cd /Users/dianchi/Openclaw/auto_crawler
pip install -r requirements.txt
```

### 2. 获取 API Key

#### RAGFlow API Key
1. 登录 RAGFlow Web UI
2. 进入 设置 → API Keys
3. 创建新 Key 并保存

#### Tavily API Key（推荐）
1. 访问 https://tavily.com 注册
2. 获取免费 API Key（每日1000次）
3. 免费额度足够个人/小团队使用

## 配置

### 方式一：环境变量（推荐）

```bash
export RAGFLOW_BASE_URL="http://localhost:9380"
export RAGFLOW_API_KEY="your-ragflow-api-key"
export TAVILY_API_KEY="your-tavily-api-key"

# 知识库ID（从RAGFlow Web UI获取）
export KB_ID_COMPETE="kb-xxx-xxx"
export KB_ID_INDUSTRY="kb-yyy-yyy"
export KB_ID_HOTSPOT="kb-zzz-zzz"
export KB_ID_SOCIAL="kb-aaa-aaa"
export KB_ID_CASE="kb-bbb-bbb"
```

### 方式二：直接编辑 config.py

```python
RAGFLOW_BASE_URL = "http://localhost:9380"
RAGFLOW_API_KEY = "your-ragflow-api-key"
TAVILY_API_KEY = "your-tavily-api-key"

KNOWLEDGE_BASE_IDS = {
    "compete": "kb-xxx-xxx",
    "industry": "kb-yyy-yyy",
    "hotspot": "kb-zzz-zzz",
    "social": "kb-aaa-aaa",
    "case": "kb-bbb-bbb",
}
```

### 创建知识库

1. 登录 RAGFlow
2. 创建 5 个知识库：
   - `auto-compete` - 竞品动态
   - `auto-industry` - 行业资讯
   - `auto-hotspot` - 热点追踪
   - `auto-social` - 社交舆情
   - `auto-case` - 成功案例
3. 复制每个知识库的 ID

## 使用

### 单次运行

```bash
cd /Users/dianchi/Openclaw/auto_crawler
python main.py --once
```

### 定时运行

```bash
cd /Users/dianchi/Openclaw/auto_crawler
python main.py
```

### 后台运行

```bash
cd /Users/dianchi/Openclaw/auto_crawler
nohup python main.py > output.log 2>&1 &
echo $! > crawler.pid
```

### 查看日志

```bash
tail -f logs/auto_crawler.log
```

### 停止服务

```bash
kill $(cat crawler.pid)
```

## 定时任务时间表

| 时间 | 分类 | 用途 |
|------|------|------|
| 08:30 | compete | 竞品晨报 |
| 09:00 | case | 成功案例 |
| 10:00 | hotspot | 热点追踪 |
| 14:00 | industry | 行业资讯 |
| 17:00 | social | 社媒舆情 |

## 自定义配置

### 修改关键词

编辑 `config.py` 中的 `KEYWORDS` 字典：

```python
KEYWORDS = {
    "compete": [
        "五菱汽车 新车 发布 2024",
        "吉利汽车 新品 上市",
        # 添加更多关键词...
    ],
}
```

### 修改定时时间

编辑 `config.py` 中的 `SCHEDULE_TIMES` 字典：

```python
SCHEDULE_TIMES = {
    "compete": "08:30",
    # 修改为你的时间...
}
```

### 修改抓取频率

编辑 `main.py` 中的 schedule 配置：

```python
schedule.every().day.at("08:30").do(job_compete)
# 改为每小时
schedule.every().hour.at(":00").do(job_compete)
```

## 故障排查

### 连接 RAGFlow 失败

1. 检查 RAGFlow 服务是否运行
2. 检查 `RAGFLOW_BASE_URL` 是否正确
3. 检查 `RAGFLOW_API_KEY` 是否有效

```python
# 测试连接
from uploader import RAGFlowUploader
uploader = RAGFlowUploader()
print(uploader.check_connection())
```

### Tavily 搜索失败

1. 检查 `TAVILY_API_KEY` 是否正确
2. 确认 Key 还有剩余配额
3. 脚本会自动切换到 DuckDuckGo 备选

### 上传失败

1. 检查 `KB_ID_*` 是否正确
2. 确认知识库存在且可访问
3. 查看 RAGFlow 服务日志

## Systemd 服务配置（Linux）

创建 `/etc/systemd/system/auto-crawler.service`：

```ini
[Unit]
Description=Auto Crawler for RAGFlow
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Openclaw/auto_crawler
Environment="RAGFLOW_BASE_URL=http://localhost:9380"
Environment="RAGFLOW_API_KEY=your-key"
Environment="TAVILY_API_KEY=your-key"
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启用服务：

```bash
sudo systemctl enable auto-crawler
sudo systemctl start auto-crawler
sudo systemctl status auto-crawler
```

## 监控

### 查看运行状态

```bash
ps aux | grep "main.py"
```

### 查看定时任务状态

```bash
# 如果使用了 systemd
sudo systemctl status auto-crawler
journalctl -u auto-crawler -f
```

### 检查日志

```bash
tail -f /Users/dianchi/Openclaw/auto_crawler/logs/auto_crawler.log
```

## License

MIT
