# 股票与金融分析 Agent Skill

这是一个完整的 OpenClaw Agent Skill，提供专业的股票市场和金融数据分析功能，包含 12 个专业子代理。

## 目录结构

```
skills/stock-analysis/
├── SKILL.md              # Skill 文档和触发词
├── stock_agents.py       # 子代理实现模块
├── example_usage.py      # 使用示例
└── README.md             # 本文件
```

## 子代理列表

| 子代理名称 | 中文名称 | 功能描述 |
|-----------|---------|---------|
| **stock_quote_fetcher** | 股票行情获取器 | 获取实时股票价格、历史行情、市场数据 |
| **balance_sheet_fetcher** | 资产负债表获取器 | 获取公司资产负债表数据 |
| **income_statement_fetcher** | 利润表获取器 | 获取公司利润表数据 |
| **cash_flow_statement_fetcher** | 现金流量表获取器 | 获取公司现金流量表数据 |
| **core_operating_data_fetcher** | 核心运营数据获取器 | 获取财务指标、估值比率 |
| **financial_report_collector** | 财务报告收集器 | 整合所有财务报表数据 |
| **asset_valuator** | 资产评估师 | 评估企业资产价值 |
| **dcf_valuator** | DCF估值师 | 执行贴现现金流估值 |
| **pestel_analyst** | PESTEL分析师 | 宏观环境分析 |
| **porter_five_forces_analyst** | 波特五力分析师 | 行业竞争格局分析 |
| **economic_model_analyst** | 经济模型分析师 | 宏观经济预测 |
| **math_calculator** | 数学计算器 | 财务计算、统计分析 |

## 快速开始

### 基本使用

```python
import asyncio
from stock_agents import StockQuoteFetcher, DCFValuator

async def main():
    # 获取股票行情
    quote_agent = StockQuoteFetcher()
    result = await quote_agent.execute(stock_code="AAPL")
    print(f"当前价格: ${result.data['current_price']}")
    
    # DCF估值
    dcf_agent = DCFValuator()
    result = await dcf_agent.execute(
        stock_code="AAPL",
        forecast_period=5,
        terminal_growth_rate=0.03,
        discount_rate=0.10
    )
    print(f"内在价值: ${result.data['intrinsic_value']:.2f}")

asyncio.run(main())
```

### 使用编排器运行完整分析

```python
import asyncio
from stock_agents import StockAnalysisOrchestrator

async def main():
    orchestrator = StockAnalysisOrchestrator()
    
    # 运行完整分析
    analysis = await orchestrator.run_comprehensive_analysis(
        stock_code="AAPL",
        industry="technology",
        region="global"
    )
    
    print(f"分析时间: {analysis['analysis_timestamp']}")
    print(f"市场数据: {analysis['results']['market_data']}")
    print(f"估值结果: {analysis['results']['valuation']}")

asyncio.run(main())
```

## 运行示例

```bash
cd skills/stock-analysis
python example_usage.py
```

## 触发词

当用户输入以下内容时，此 skill 会被自动触发：

- "stock analysis" / "股票分析"
- "market analysis" / "市场分析"
- "financial analysis" / "财务分析"
- "investment advice" / "投资建议"
- "DCF valuation" / "DCF估值"
- "PESTEL analysis" / "PESTEL分析"
- "Porter five forces" / "波特五力"
- "balance sheet" / "资产负债表"
- "cash flow" / "现金流量"
- "income statement" / "利润表"

## 与 ClawTeam 集成

可以使用 ClawTeam 来协调这些子代理：

```bash
# 创建股票分析团队
clawteam team spawn-team stock-analysis -d "Analyze investment value" -n coordinator

# 创建任务
clawteam task create stock-analysis "Fetch stock quote" -o stock_quote_fetcher

# 生成代理
clawteam spawn -t stock-analysis -n stock_quote_fetcher --task "Fetch real-time data"

# 监控进度
clawteam board show stock-analysis
```

## 数据结构

所有子代理返回统一的结果格式：

```python
{
    "success": bool,
    "data": Any,
    "metadata": {
        "timestamp": str,
        "source": str,
        ...
    },
    "errors": List[str]
}
```

## 扩展开发

### 添加新的子代理

1. 继承 `BaseSubAgent` 基类
2. 实现 `_do_execute()` 方法
3. 可选：实现 `validate_input()` 方法
4. 在 `StockAnalysisOrchestrator` 中注册

```python
class MyNewAgent(BaseSubAgent):
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.name = "my_new_agent"
    
    def validate_input(self, **kwargs) -&gt; bool:
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs) -&gt; AgentResult:
        # 实现你的逻辑
        return AgentResult(success=True, data={...})
```

## 注意事项

- 当前实现使用模拟数据，生产环境需要接入真实的金融数据源
- 建议接入 Yahoo Finance、Alpha Vantage、Tushare 等 API
- 所有分析仅供参考，不构成投资建议

## 许可证

本 skill 是 OpenClaw 项目的一部分，遵循相应的开源许可证。
