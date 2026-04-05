# 配置指南 - 接入真实数据

## 📋 目录
1. [快速开始](#快速开始)
2. [数据源配置](#数据源配置)
3. [环境变量](#环境变量)
4. [安装依赖](#安装依赖)
5. [配置文件说明](#配置文件说明)

---

## 快速开始

### 1️⃣ 创建默认配置

```bash
cd skills/stock-analysis
python3 -c "
import config
config.create_default_config()
print('配置文件已创建！')
"
```

这会创建：
- `config.json` - 主配置文件
- `.env.example` - 环境变量模板

### 2️⃣ 配置数据源

你有两个选择：

#### 选项 A: 使用 AkShare（推荐，无需 API Key）

```bash
# 1. 安装 akshare
pip install akshare

# 2. 编辑 config.json，设置 use_mock_data 为 false
```

#### 选项 B: 使用 Tushare（需要 API Key）

```bash
# 1. 注册并获取 Token: https://tushare.pro/register
# 2. 复制 .env.example 为 .env
cp .env.example .env

# 3. 编辑 .env，填入你的 Tushare Token
TUSHARE_TOKEN=你的_token_here

# 4. 安装 tushare
pip install tushare

# 5. 编辑 config.json，设置 use_mock_data 为 false
```

---

## 数据源配置

### Tushare 配置

| 配置项 | 说明 | 必填 |
|-------|------|------|
| `api_key` | Tushare Token | 是 |
| `enabled` | 是否启用 | 否 |
| `timeout` | 请求超时（秒）| 否 |
| `cache_enabled` | 启用缓存 | 否 |
| `cache_ttl` | 缓存有效期（秒）| 否 |

### AkShare 配置

| 配置项 | 说明 | 必填 |
|-------|------|------|
| `enabled` | 是否启用 | 否 |
| `timeout` | 请求超时（秒）| 否 |
| `cache_enabled` | 启用缓存 | 否 |
| `cache_ttl` | 缓存有效期（秒）| 否 |

---

## 环境变量

创建 `.env` 文件：

```bash
# 复制模板
cp .env.example .env
```

编辑 `.env`：

```env
# Tushare Token
TUSHARE_TOKEN=your_tushare_token_here

# 其他可选配置
# LOG_LEVEL=INFO
# CACHE_DIR=./cache
```

---

## 安装依赖

### 完整安装（推荐）

```bash
pip install tushare akshare pandas
```

### 最小安装（仅模拟数据）

```bash
# 无需安装额外依赖，直接使用模拟数据
```

### 单独安装

```bash
# 仅安装 Tushare
pip install tushare

# 仅安装 AkShare
pip install akshare
```

---

## 配置文件说明

### config.json 结构

```json
{
  "use_mock_data": true,
  "risk_free_rate": 0.03,
  "market_return": 0.08,
  "default_discount_rate": 0.1,
  "default_forecast_period": 5,
  "default_terminal_growth": 0.03,
  "watchlist": ["600519", "000858", ...],
  "industries": ["消费", "新能源", "金融", ...],
  "data_sources": {
    "tushare": { ... },
    "akshare": { ... },
    "mock": { ... }
  }
}
```

### 主要配置项

| 配置项 | 说明 | 默认值 |
|-------|------|--------|
| `use_mock_data` | 使用模拟数据 | `true` |
| `risk_free_rate` | 无风险利率 | `0.03` (3%) |
| `market_return` | 市场收益率 | `0.08` (8%) |
| `default_discount_rate` | 默认折现率 | `0.1` (10%) |
| `default_forecast_period` | 默认预测期 | `5` 年 |
| `default_terminal_growth` | 永续增长率 | `0.03` (3%) |

---

## 切换到真实数据

### 步骤 1: 修改 config.json

```json
{
  "use_mock_data": false
}
```

### 步骤 2: 选择数据源

在 `config.json` 的 `data_sources` 中启用：

```json
{
  "data_sources": {
    "akshare": {
      "enabled": true
    },
    "tushare": {
      "enabled": true,
      "api_key": "your_token"
    }
  }
}
```

### 步骤 3: 运行测试

```bash
python3 complete.py
```

---

## 数据源对比

| 特性 | Tushare | AkShare | 模拟数据 |
|-----|---------|---------|---------|
| 需要 API Key | ✅ | ❌ | ❌ |
| A 股支持 | ✅ | ✅ | ✅ |
| 行情数据 | ✅ | ✅ | ✅ |
| 财务报表 | ✅ | ✅ | ✅ |
| 免费额度 | 有限 | 无限 | 无限 |
| 稳定性 | 高 | 中 | 极高 |

---

## 常见问题

### Q: 如何切换回模拟数据？

A: 修改 `config.json`：
```json
{
  "use_mock_data": true
}
```

### Q: 为什么推荐 AkShare？

A: AkShare 无需 API Key，完全免费，数据更新及时。

### Q: Tushare 的积分不够怎么办？

A: 
1. 使用 AkShare 作为替代
2. 每天签到获取积分
3. 邀请好友获取积分

### Q: 缓存的数据在哪里？

A: 缓存在内存中，程序重启后会失效。可以修改代码实现持久化缓存。

---

## 下一步

配置完成后，运行：

```bash
python3 complete.py
```

享受真实的 A 股数据分析！🚀
