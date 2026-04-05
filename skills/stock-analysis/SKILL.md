
---
name: Stock &amp; Financial Analysis
description: &gt;
  This skill should be used when the user asks for stock market analysis, financial data analysis, investment recommendations,
  technical analysis, fundamental analysis, risk assessment, or any finance-related inquiries. Trigger phrases: &quot;stock analysis&quot;,
  &quot;market analysis&quot;, &quot;financial analysis&quot;, &quot;investment advice&quot;, &quot;technical analysis&quot;, &quot;fundamental analysis&quot;, &quot;stock recommendation&quot;,
  &quot;DCF valuation&quot;, &quot;PESTEL analysis&quot;, &quot;Porter five forces&quot;, &quot;balance sheet&quot;, &quot;cash flow&quot;, &quot;income statement&quot;.
version: 2.0.0
---

# 股票与金融分析技能

专业的股票市场与金融数据分析技能，涵盖股票数据获取、技术分析、基本面分析、风险评估、投资建议等全方位金融决策支持。

---

## 子代理系统架构

本技能采用多代理协作架构，包含以下专业子代理：

### 子代理列表

| 子代理名称 | 中文名称 | 职责描述 |
|-----------|---------|---------|
| **asset_valuator** | 资产评估师 | 评估企业资产价值，包括有形资产和无形资产 |
| **balance_sheet_fetcher** | 资产负债表获取器 | 获取和解析公司资产负债表数据 |
| **cash_flow_statement_fetcher** | 现金流量表获取器 | 获取和解析公司现金流量表数据 |
| **core_operating_data_fetcher** | 核心运营数据获取器 | 获取公司核心运营指标数据 |
| **dcf_valuator** | DCF估值师 | 执行贴现现金流估值分析 |
| **economic_model_analyst** | 经济模型分析师 | 经济模型分析与宏观经济预测 |
| **financial_report_collector** | 财务报告收集器 | 收集和整合各类财务报告 |
| **income_statement_fetcher** | 利润表获取器 | 获取和解析公司利润表数据 |
| **math_calculator** | 数学计算器 | 处理复杂财务计算和数学运算 |
| **pestel_analyst** | PESTEL分析师 | 宏观环境分析（政治、经济、社会、技术、环境、法律） |
| **porter_five_forces_analyst** | 波特五力分析师 | 行业竞争格局分析 |
| **stock_quote_fetcher** | 股票行情获取器 | 获取实时股票行情和历史数据 |

---

## 核心功能

---

## 核心功能

### 1. 股票数据获取与查询
- 实时股票价格查询
- 历史行情数据获取
- 股票基本信息查询
- 市场指数数据
- 板块行情数据

### 2. 技术分析
- K线图分析
- 技术指标计算（MA、MACD、KDJ、RSI、BOLL等）
- 趋势分析
- 支撑位与阻力位识别
- 买卖信号识别

### 3. 基本面分析
- 公司财务报表分析
- 财务指标计算（PE、PB、ROE、ROA等）
- 盈利能力分析
- 偿债能力分析
- 成长性分析

### 4. 风险评估
- 波动率分析
- Beta系数
- 风险价值（VaR）
- 投资组合风险评估
- 风险提示与警示

### 5. 投资建议
- 股票评级与推荐
- 投资策略建议
- 仓位管理建议
- 止损止盈建议
- 投资组合优化

---

## 技术分析框架

### 常用技术指标

```
1. 移动平均线（MA）
   - MA5、MA10、MA20、MA60、MA120、MA250
   - 金叉与死叉信号
   - 均线支撑与阻力

2. MACD（指数平滑异同移动平均线）
   - DIF线、DEA线、MACD柱
   - 金叉买入信号
   - 死叉卖出信号
   - 顶背离与底背离

3. KDJ（随机指标）
   - K线、D线、J线
   - 超买（&gt;80）与超卖（&lt;20）
   - 金叉与死叉
   - 背离信号

4. RSI（相对强弱指标）
   - 超买（&gt;70）与超卖（&lt;30）
   - 顶背离与底背离
   - 趋势确认

5. BOLL（布林带）
   - 上轨、中轨、下轨
   - 突破上轨超买
   - 跌破下轨超卖
   - 收口与开口

6. 成交量（Volume）
   - 量价配合分析
   - 放量与缩量
   - 量价背离
```

### K线形态分析

```
上涨形态：
- 红三兵
- 早晨之星
- 曙光初现
- 旭日东升
- 看涨吞没

下跌形态：
- 黑三鸦
- 黄昏之星
- 乌云盖顶
- 倾盆大雨
- 看跌吞没

转折形态：
- 十字星
- 螺旋桨
- 锤头与吊颈
- 倒锤头与射击之星
```

---

## 基本面分析框架

### 财务指标体系

```
1. 估值指标
   - 市盈率（PE）= 股价 / 每股收益
   - 市净率（PB）= 股价 / 每股净资产
   - 市销率（PS）= 股价 / 每股营收
   - 市值/EBITDA

2. 盈利能力指标
   - 净资产收益率（ROE）= 净利润 / 股东权益
   - 总资产收益率（ROA）= 净利润 / 总资产
   - 毛利率 = （营收 - 成本）/ 营收
   - 净利率 = 净利润 / 营收

3. 偿债能力指标
   - 流动比率 = 流动资产 / 流动负债
   - 速动比率 = （流动资产 - 存货）/ 流动负债
   - 资产负债率 = 总负债 / 总资产
   - 利息保障倍数 = EBIT / 利息费用

4. 成长性指标
   - 营收增长率 = （本期营收 - 上期营收）/ 上期营收
   - 净利润增长率 = （本期净利润 - 上期净利润）/ 上期净利润
   - 每股收益增长率
   - 净资产增长率

5. 运营效率指标
   - 存货周转率 = 营业成本 / 平均存货
   - 应收账款周转率 = 营收 / 平均应收账款
   - 总资产周转率 = 营收 / 平均总资产
```

### 财务报表分析

```
资产负债表分析：
- 资产结构分析
- 负债结构分析
- 所有者权益分析
- 资本结构评估

利润表分析：
- 收入结构分析
- 成本费用分析
- 利润构成分析
- 盈利质量评估

现金流量表分析：
- 经营现金流分析
- 投资现金流分析
- 筹资现金流分析
- 现金流质量评估
```

---

## 风险评估框架

### 市场风险指标

```
1. 波动率（Volatility）
   - 历史波动率
   - 隐含波动率
   - 年化波动率

2. Beta系数
   - Beta &gt; 1：波动大于市场
   - Beta = 1：波动与市场相当
   - Beta &lt; 1：波动小于市场

3. 最大回撤（Max Drawdown）
   - 历史最大亏损幅度
   - 回撤恢复时间

4. 风险价值（VaR）
   - 置信度：95%、99%
   - 持有期：1天、1周、1月
   - 最大可能损失

5. 夏普比率（Sharpe Ratio）
   - （年化收益率 - 无风险利率）/ 年化波动率
   - 衡量风险调整后收益
```

### 投资组合风险

```
1. 分散化分析
   - 行业分布
   - 个股集中度
   - 相关性分析

2. 压力测试
   - 极端市场情景
   - 历史危机情景
   - 敏感性分析

3. 风险控制指标
   - 最大持仓比例
   - 单一行业上限
   - 止损位设置
```

---

## 投资策略框架

### 常见投资策略

```
1. 价值投资
   - 寻找低估值股票
   - 安全边际原则
   - 长期持有
   - 代表：巴菲特

2. 成长投资
   - 寻找高成长公司
   - 关注营收和利润增长
   - 愿意支付溢价
   - 代表：彼得·林奇

3. 技术分析投资
   - 基于图表和指标
   - 趋势跟踪
   - 突破交易
   - 代表：利弗莫尔

4. 量化投资
   - 数学模型驱动
   - 多因子模型
   - 系统化交易
   - 代表：西蒙斯

5. 指数投资
   - 跟踪市场指数
   - 分散化投资
   - 低费率
   - 代表：约翰·博格
```

### 投资决策流程

```
1. 宏观分析
   - 经济周期判断
   - 货币政策分析
   - 财政政策分析
   - 行业景气度分析

2. 行业分析
   - 行业生命周期
   - 竞争格局分析
   - 政策影响分析
   - 发展趋势研判

3. 公司分析
   - 商业模式分析
   - 竞争优势分析
   - 管理层评估
   - 财务状况分析

4. 估值分析
   - 绝对估值：DCF、DDM
   - 相对估值：PE、PB、PS
   - 估值区间确定

5. 投资决策
   - 投资评级确定
   - 目标价格设定
   - 仓位建议
   - 风险提示
```

---

## 市场分析框架

### 宏观经济分析

```
经济指标：
- GDP增长率
- CPI、PPI
- 失业率
- PMI（制造业、非制造业）
- 社融数据
- M2增速

货币政策：
- 利率政策
- 存款准备金率
- 公开市场操作
- 汇率政策

财政政策：
- 财政支出
- 税收政策
- 政府债务
- 基建投资
```

### 市场情绪分析

```
情绪指标：
- 融资融券余额
- 新开户数
- 换手率
- 涨跌停比
- 恐慌指数（VIX）

资金流向：
- 北向资金
- 南向资金
- 主力资金
- 机构资金动向
- 散户资金动向
```

---

## 风险提示与免责声明

```
重要提示：
1. 本分析仅供参考，不构成投资建议
2. 股市有风险，投资需谨慎
3. 过往业绩不代表未来表现
4. 请独立做出投资决策
5. 投资有风险，入市需谨慎

风险提示：
- 市场波动风险
- 政策风险
- 公司经营风险
- 流动性风险
- 黑天鹅事件风险
```

---

## 典型工作流程

1. **数据收集**：获取股票基本信息、行情数据、财务数据
2. **技术分析**：分析K线形态、技术指标、成交量
3. **基本面分析**：分析财务报表、财务指标、公司经营
4. **风险评估**：评估市场风险、个股风险、投资组合风险
5. **估值分析**：进行绝对估值和相对估值，确定合理价格
6. **投资建议**：给出投资评级、目标价格、仓位建议
7. **风险提示**：提示相关风险，给出免责声明

---

## 示例提示词

```
分析股票[股票代码/名称]的投资价值：
- 分析周期：[时间范围]
- 分析维度：[技术面/基本面/综合]
- 对比基准：[大盘指数/行业平均]
- 需要包含：基本情况、技术分析、基本面分析、估值分析、投资建议、风险提示
```

```
为[股票代码/名称]进行技术分析：
- 分析周期：[K线周期]
- 技术指标：[MA/MACD/KDJ/RSI/BOLL]
- 需要包含：K线形态分析、技术指标分析、支撑阻力位、买卖信号
```

```
评估[股票代码/名称]的财务状况：
- 分析期间：[财务期间]
- 关注重点：[盈利能力/偿债能力/成长性]
- 需要包含：财务指标分析、财务报表解读、财务风险评估、财务建议
```

```
构建投资组合：
- 投资金额：[金额]
- 风险偏好：[保守/稳健/进取]
- 投资期限：[期限]
- 需要包含：股票选择、仓位配置、风险分析、收益预期、风险提示
```

---

## 子代理协作工作流程

### 完整股票分析流程

```
用户查询
    ↓
[stock_quote_fetcher] 获取实时行情和历史数据
    ↓
    ├─→ [balance_sheet_fetcher] 获取资产负债表
    ├─→ [income_statement_fetcher] 获取利润表
    └─→ [cash_flow_statement_fetcher] 获取现金流量表
    ↓
[financial_report_collector] 整合所有财务数据
    ↓
[core_operating_data_fetcher] 提取核心运营指标
    ↓
    ├─→ [asset_valuator] 资产评估
    └─→ [dcf_valuator] DCF估值分析
    ↓
    ├─→ [pestel_analyst] 宏观环境分析
    ├─→ [porter_five_forces_analyst] 行业竞争分析
    └─→ [economic_model_analyst] 经济模型分析
    ↓
[math_calculator] 执行复杂财务计算
    ↓
输出完整投资研究报告
```

### 子代理调用示例

#### 示例 1: 基础财务数据获取
```python
# 调用资产负债表获取器
result = balance_sheet_fetcher.execute(stock_code="AAPL")
# 返回：资产负债表数据结构

# 调用利润表获取器
result = income_statement_fetcher.execute(stock_code="AAPL")
# 返回：利润表数据结构

# 调用现金流量表获取器
result = cash_flow_statement_fetcher.execute(stock_code="AAPL")
# 返回：现金流量表数据结构
```

#### 示例 2: 估值分析
```python
# DCF估值
valuation_result = dcf_valuator.execute(
    stock_code="AAPL",
    forecast_period=5,
    terminal_growth_rate=0.03,
    discount_rate=0.1
)
# 返回：DCF估值结果，包括内在价值、敏感性分析等

# 资产评估
asset_value = asset_valuator.execute(
    balance_sheet_data=balance_data,
    include_intangibles=True
)
# 返回：资产估值详情
```

#### 示例 3: 战略分析
```python
# PESTEL分析
pestel_report = pestel_analyst.execute(
    industry="technology",
    region="global"
)
# 返回：政治、经济、社会、技术、环境、法律六大维度分析

# 波特五力分析
porter_report = porter_five_forces_analyst.execute(
    industry="semiconductor",
    company="NVDA"
)
# 返回：供应商议价能力、购买者议价能力、新进入者威胁、替代品威胁、同业竞争程度分析
```

---

## 子代理配置

### 子代理基类接口

所有子代理实现以下统一接口：

```python
class BaseSubAgent:
    def __init__(self, config: Dict = None):
        pass
    
    def execute(self, **kwargs) -&gt; Dict:
        pass
    
    def validate_input(self, **kwargs) -&gt; bool:
        pass
    
    def get_capabilities(self) -&gt; List[str]:
        pass
```

### 数据格式规范

所有子代理返回标准化数据格式：

```python
{
    "success": bool,
    "data": Any,
    "metadata": {
        "timestamp": str,
        "source": str,
        "version": str
    },
    "errors": List[str]
}
```

---

## 使用 ClawTeam 集成

可以使用 ClawTeam 来协调这些子代理：

```bash
# 创建股票分析团队
clawteam team spawn-team stock-analysis -d "Analyze investment value of stocks" -n coordinator

# 创建任务链
clawteam task create stock-analysis "Fetch stock quote" -o stock_quote_fetcher
clawteam task create stock-analysis "Fetch balance sheet" -o balance_sheet_fetcher --blocked-by &lt;quote-task-id&gt;
clawteam task create stock-analysis "Fetch income statement" -o income_statement_fetcher --blocked-by &lt;quote-task-id&gt;
clawteam task create stock-analysis "Fetch cash flow" -o cash_flow_statement_fetcher --blocked-by &lt;quote-task-id&gt;
clawteam task create stock-analysis "DCF valuation" -o dcf_valuator --blocked-by &lt;financial-tasks&gt;
clawteam task create stock-analysis "PESTEL analysis" -o pestel_analyst --blocked-by &lt;quote-task-id&gt;

# 生成代理
clawteam spawn -t stock-analysis -n stock_quote_fetcher --task "Fetch real-time stock data for {ticker}"
clawteam spawn -t stock-analysis -n balance_sheet_fetcher --task "Retrieve balance sheet data"
clawteam spawn -t stock-analysis -n dcf_valuator --task "Perform DCF valuation analysis"

# 监控进度
clawteam board show stock-analysis
```

