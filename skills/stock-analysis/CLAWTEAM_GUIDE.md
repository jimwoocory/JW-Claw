# ClawTeam 使用指南 - 股票分析系统

本指南教你如何在 ClawTeam 中使用股票分析系统。

---

## 📋 目录
1. [快速开始 - 使用预构建模板](#快速开始---使用预构建模板)
2. [手动创建团队](#手动创建团队)
3. [任务链配置](#任务链配置)
4. [代理角色定义](#代理角色定义)
5. [完整示例](#完整示例)

---

## 快速开始 - 使用预构建模板

### 方式一：一键启动（推荐）

```bash
# 进入项目目录
cd /Users/dianchi/Openclaw

# 启动股票分析团队
clawteam launch research-paper --team stock-analysis --goal "分析 A 股投资机会"
```

---

## 手动创建团队

### 步骤 1: 创建团队和协调器

```bash
# 1. 创建团队
clawteam team spawn-team stock-analysis -d "A 股投资分析团队" -n coordinator

# 2. 查看团队状态
clawteam team status stock-analysis
```

### 步骤 2: 创建任务链

根据我们的 12 个子代理，创建任务链：

```bash
# [任务 1] 获取股票行情
clawteam task create stock-analysis "获取股票行情数据" -o stock_quote_fetcher

# [任务 2] 获取资产负债表
clawteam task create stock-analysis "获取资产负债表" -o balance_sheet_fetcher

# [任务 3] 获取利润表
clawteam task create stock-analysis "获取利润表" -o income_statement_fetcher

# [任务 4] 获取现金流量表
clawteam task create stock-analysis "获取现金流量表" -o cash_flow_statement_fetcher

# [任务 5] 获取核心运营指标
clawteam task create stock-analysis "获取核心运营指标" -o core_operating_data_fetcher

# [任务 6] 整合财务报告
clawteam task create stock-analysis "整合财务报告" -o financial_report_collector

# [任务 7] 资产评估
clawteam task create stock-analysis "资产评估" -o asset_valuator

# [任务 8] DCF 估值
clawteam task create stock-analysis "DCF 估值分析" -o dcf_valuator

# [任务 9] PESTEL 宏观分析
clawteam task create stock-analysis "PESTEL 宏观环境分析" -o pestel_analyst

# [任务 10] 波特五力分析
clawteam task create stock-analysis "波特五力行业分析" -o porter_five_forces_analyst

# [任务 11] 经济模型分析
clawteam task create stock-analysis "宏观经济模型分析" -o economic_model_analyst

# [任务 12] 数学计算
clawteam task create stock-analysis "财务计算与统计" -o math_calculator

# [任务 13] 生成最终报告
clawteam task create stock-analysis "生成投资分析报告" -o coordinator
```

### 步骤 3: 设置任务依赖关系

```bash
# 查看所有任务，获取任务 ID
clawteam task list stock-analysis

# 设置依赖关系（示例，需要替换为实际的任务 ID）
# 假设任务 1-5 的 ID 分别为 t1, t2, t3, t4, t5
# 任务 6 依赖于任务 1-5
# clawteam task update stock-analysis <task6-id> --blocked-by <t1>,<t2>,<t3>,<t4>,<t5>
```

### 步骤 4: 生成代理

```bash
# 生成各个专业子代理
clawteam spawn -t stock-analysis -n stock_quote_fetcher --task "获取实时 A 股行情数据，包括价格、成交量、市值等"

clawteam spawn -t stock-analysis -n balance_sheet_fetcher --task "获取公司资产负债表数据，分析资产结构"

clawteam spawn -t stock-analysis -n income_statement_fetcher --task "获取公司利润表，分析营收和利润"

clawteam spawn -t stock-analysis -n cash_flow_statement_fetcher --task "获取现金流量表，分析现金流状况"

clawteam spawn -t stock-analysis -n core_operating_data_fetcher --task "计算和分析核心财务指标，PE、ROE、毛利率等"

clawteam spawn -t stock-analysis -n financial_report_collector --task "整合所有财务报表数据"

clawteam spawn -t stock-analysis -n asset_valuator --task "评估公司资产价值"

clawteam spawn -t stock-analysis -n dcf_valuator --task "执行 DCF 贴现现金流估值，计算内在价值"

clawteam spawn -t stock-analysis -n pestel_analyst --task "PESTEL 宏观环境分析，政治、经济、社会、技术、环境、法律"

clawteam spawn -t stock-analysis -n porter_five_forces_analyst --task "波特五力分析，评估行业竞争格局"

clawteam spawn -t stock-analysis -n economic_model_analyst --task "宏观经济模型分析与预测"

clawteam spawn -t stock-analysis -n math_calculator --task "执行复杂财务计算和统计分析"

clawteam spawn -t stock-analysis -n coordinator --task "协调所有代理，生成最终的投资分析报告"
```

### 步骤 5: 监控进度

```bash
# 查看看板
clawteam board show stock-analysis

# 实时监控
clawteam board live stock-analysis

# Tmux 平铺视图
clawteam board attach stock-analysis
```

---

## 任务链配置

### 完整任务依赖图

```
┌─────────────────────────────────────────────────────────┐
│                    股票分析工作流                        │
└─────────────────────────────────────────────────────────┘

阶段 1: 数据获取 (并行)
├── [1] stock_quote_fetcher      ──┐
├── [2] balance_sheet_fetcher      ─┤
├── [3] income_statement_fetcher   ├──→ [6] financial_report_collector
├── [4] cash_flow_statement_fetcher ─┤
└── [5] core_operating_data_fetcher  ──┘

阶段 2: 估值分析 (并行)
├── [7] asset_valuator
└── [8] dcf_valuator

阶段 3: 战略分析 (并行)
├── [9] pestel_analyst
├── [10] porter_five_forces_analyst
└── [11] economic_model_analyst

阶段 4: 计算支持
└── [12] math_calculator

阶段 5: 最终报告
└── [13] coordinator
```

---

## 代理角色定义

### 12 个专业代理的角色描述

| 代理名称 | 角色 | 任务描述 |
|---------|------|---------|
| **stock_quote_fetcher** | 行情分析师 | 获取实时股票行情、历史数据、市场统计 |
| **balance_sheet_fetcher** | 资产分析师 | 获取和解析资产负债表 |
| **income_statement_fetcher** | 利润分析师 | 获取和解析利润表 |
| **cash_flow_statement_fetcher** | 现金流分析师 | 获取和解析现金流量表 |
| **core_operating_data_fetcher** | 运营分析师 | 计算核心财务指标 |
| **financial_report_collector** | 报告整合师 | 整合所有财务报告 |
| **asset_valuator** | 资产评估师 | 评估企业资产价值 |
| **dcf_valuator** | DCF估值师 | 执行贴现现金流估值 |
| **pestel_analyst** | 宏观分析师 | PESTEL 宏观环境分析 |
| **porter_five_forces_analyst** | 行业分析师 | 波特五力竞争分析 |
| **economic_model_analyst** | 经济分析师 | 宏观经济模型分析 |
| **math_calculator** | 计算专家 | 财务计算和统计 |
| **coordinator** | 协调员 | 整合分析，生成报告 |

---

## 完整示例

### 一次性完整执行脚本

```bash
#!/bin/bash
# 股票分析团队完整启动脚本

TEAM_NAME="stock-analysis"

echo "🚀 启动股票分析团队..."

# 1. 创建团队
clawteam team spawn-team $TEAM_NAME -d "A 股投资分析团队" -n coordinator

# 2. 创建任务
echo "📋 创建任务..."

# 数据获取任务
clawteam task create $TEAM_NAME "获取股票行情数据" -o stock_quote_fetcher
clawteam task create $TEAM_NAME "获取资产负债表" -o balance_sheet_fetcher
clawteam task create $TEAM_NAME "获取利润表" -o income_statement_fetcher
clawteam task create $TEAM_NAME "获取现金流量表" -o cash_flow_statement_fetcher
clawteam task create $TEAM_NAME "获取核心运营指标" -o core_operating_data_fetcher

# 整合任务
clawteam task create $TEAM_NAME "整合财务报告" -o financial_report_collector

# 估值任务
clawteam task create $TEAM_NAME "资产评估" -o asset_valuator
clawteam task create $TEAM_NAME "DCF 估值分析" -o dcf_valuator

# 战略分析任务
clawteam task create $TEAM_NAME "PESTEL 宏观环境分析" -o pestel_analyst
clawteam task create $TEAM_NAME "波特五力行业分析" -o porter_five_forces_analyst
clawteam task create $TEAM_NAME "宏观经济模型分析" -o economic_model_analyst

# 支持任务
clawteam task create $TEAM_NAME "财务计算与统计" -o math_calculator

# 最终报告
clawteam task create $TEAM_NAME "生成投资分析报告" -o coordinator

echo "🤖 生成代理..."

# 3. 生成代理
clawteam spawn -t $TEAM_NAME -n stock_quote_fetcher --task "获取实时 A 股行情数据，包括价格、成交量、市值等"
clawteam spawn -t $TEAM_NAME -n balance_sheet_fetcher --task "获取公司资产负债表数据"
clawteam spawn -t $TEAM_NAME -n income_statement_fetcher --task "获取公司利润表，分析营收和利润"
clawteam spawn -t $TEAM_NAME -n cash_flow_statement_fetcher --task "获取现金流量表"
clawteam spawn -t $TEAM_NAME -n core_operating_data_fetcher --task "计算核心财务指标"
clawteam spawn -t $TEAM_NAME -n financial_report_collector --task "整合所有财务报表"
clawteam spawn -t $TEAM_NAME -n asset_valuator --task "评估公司资产价值"
clawteam spawn -t $TEAM_NAME -n dcf_valuator --task "执行 DCF 贴现现金流估值"
clawteam spawn -t $TEAM_NAME -n pestel_analyst --task "PESTEL 宏观环境分析"
clawteam spawn -t $TEAM_NAME -n porter_five_forces_analyst --task "波特五力行业竞争分析"
clawteam spawn -t $TEAM_NAME -n economic_model_analyst --task "宏观经济模型分析"
clawteam spawn -t $TEAM_NAME -n math_calculator --task "执行复杂财务计算"
clawteam spawn -t $TEAM_NAME -n coordinator --task "协调所有代理，生成最终投资分析报告"

echo "✅ 团队启动完成！"
echo "📊 查看进度: clawteam board show $TEAM_NAME"
```

---

## 监控和调试

### 常用命令

```bash
# 查看任务列表
clawteam task list stock-analysis

# 查看团队成员
clawteam team status stock-analysis

# 查看看板
clawteam board show stock-analysis

# 等待所有任务完成
clawteam task wait stock-analysis

# 查看成本
clawteam cost show stock-analysis

# 查看统计
clawteam task stats stock-analysis
```

### 清理

```bash
# 清理团队
clawteam team cleanup stock-analysis --force
```

---

## 下一步

配置完成后，你可以：

1. 运行完整分析：`python3 complete.py`
2. 使用 ClawTeam 看板监控进度
3. 查看生成的投资分析报告

祝你投资顺利！🚀
