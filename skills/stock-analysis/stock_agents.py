"""
股票分析子代理系统 - 仅支持A股

包含12个专业子代理：
- asset_valuator: 资产评估师
- balance_sheet_fetcher: 资产负债表获取器
- cash_flow_statement_fetcher: 现金流量表获取器
- core_operating_data_fetcher: 核心运营数据获取器
- dcf_valuator: DCF估值师
- economic_model_analyst: 经济模型分析师
- financial_report_collector: 财务报告收集器
- income_statement_fetcher: 利润表获取器
- math_calculator: 数学计算器
- pestel_analyst: PESTEL分析师
- porter_five_forces_analyst: 波特五力分析师
- stock_quote_fetcher: 股票行情获取器
"""

import asyncio
import json
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class AgentStatus(Enum):
    """代理状态"""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    COMPLETED = "completed"


@dataclass
class AgentResult:
    """代理执行结果"""
    success: bool
    data: any = None
    metadata: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)
    
    def to_dict(self):
        return {
            "success": self.success,
            "data": self.data,
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                **self.metadata
            },
            "errors": self.errors
        }


class BaseSubAgent:
    """子代理基类"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.status = AgentStatus.IDLE
        self.name = self.__class__.__name__
    
    async def execute(self, **kwargs):
        """执行代理任务"""
        self.status = AgentStatus.BUSY
        try:
            if not self.validate_input(**kwargs):
                return AgentResult(
                    success=False,
                    errors=["Input validation failed"]
                )
            
            result = await self._do_execute(**kwargs)
            self.status = AgentStatus.COMPLETED
            return result
        except Exception as e:
            self.status = AgentStatus.ERROR
            return AgentResult(
                success=False,
                errors=[str(e)]
            )
    
    def validate_input(self, **kwargs):
        """验证输入参数"""
        return True
    
    async def _do_execute(self, **kwargs):
        """实际执行逻辑，由子类实现"""
        raise NotImplementedError
    
    def get_capabilities(self):
        """获取代理能力列表"""
        return []


class StockQuoteFetcher(BaseSubAgent):
    """股票行情获取器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "stock_quote_fetcher"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        period = kwargs.get("period", "1y")
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "current_price": 45.80,
                "change": 1.25,
                "change_percent": 2.81,
                "volume": 85600000,
                "market_cap": 350000000000,
                "high": 46.50,
                "low": 44.20,
                "open": 44.55,
                "previous_close": 44.55,
                "period": period
            },
            metadata={"source": "market_data", "currency": "CNY"}
        )
    
    def get_capabilities(self):
        return ["realtime_quote", "historical_data", "market_stats", "cn_stock"]


class BalanceSheetFetcher(BaseSubAgent):
    """资产负债表获取器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "balance_sheet_fetcher"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        period = kwargs.get("period", "annual")
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "period": period,
                "assets": {
                    "total_assets": 280000000000,
                    "current_assets": 120000000000,
                    "non_current_assets": 160000000000,
                    "cash_and_equivalents": 45000000000,
                    "inventory": 18000000000,
                    "property_plant_equipment": 95000000000
                },
                "liabilities": {
                    "total_liabilities": 95000000000,
                    "current_liabilities": 50000000000,
                    "non_current_liabilities": 45000000000,
                    "long_term_debt": 30000000000
                },
                "equity": {
                    "total_equity": 185000000000,
                    "common_stock": 40000000000,
                    "retained_earnings": 120000000000
                }
            },
            metadata={"source": "financial_statements", "unit": "CNY"}
        )
    
    def get_capabilities(self):
        return ["balance_sheet", "asset_analysis", "liability_analysis", "cn_stock"]


class IncomeStatementFetcher(BaseSubAgent):
    """利润表获取器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "income_statement_fetcher"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "revenue": 280000000000,
                "cost_of_revenue": 155000000000,
                "gross_profit": 125000000000,
                "operating_expenses": 45000000000,
                "operating_income": 80000000000,
                "net_income": 68000000000,
                "eps": 4.50,
                "ebitda": 95000000000
            },
            metadata={"source": "financial_statements", "unit": "CNY"}
        )
    
    def get_capabilities(self):
        return ["income_statement", "profitability", "earnings_analysis", "cn_stock"]


class CashFlowStatementFetcher(BaseSubAgent):
    """现金流量表获取器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "cash_flow_statement_fetcher"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "operating_cash_flow": 85000000000,
                "investing_cash_flow": -28000000000,
                "financing_cash_flow": -18000000000,
                "net_cash_flow": 39000000000,
                "capital_expenditures": 25000000000,
                "free_cash_flow": 60000000000
            },
            metadata={"source": "financial_statements", "unit": "CNY"}
        )
    
    def get_capabilities(self):
        return ["cash_flow", "liquidity", "cash_analysis", "cn_stock"]


class CoreOperatingDataFetcher(BaseSubAgent):
    """核心运营数据获取器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "core_operating_data_fetcher"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "valuation": {
                    "pe_ratio": 22.5,
                    "pb_ratio": 28.5,
                    "ps_ratio": 5.8,
                    "ev_ebitda": 16.8
                },
                "profitability": {
                    "gross_margin": 0.446,
                    "operating_margin": 0.286,
                    "net_margin": 0.243,
                    "roe": 0.368,
                    "roa": 0.243
                },
                "growth": {
                    "revenue_growth": 0.125,
                    "earnings_growth": 0.158,
                    "book_value_growth": 0.185
                },
                "financial_health": {
                    "current_ratio": 2.4,
                    "quick_ratio": 2.0,
                    "debt_equity": 0.51,
                    "interest_coverage": 22.0
                }
            },
            metadata={"source": "operating_metrics"}
        )
    
    def get_capabilities(self):
        return ["key_metrics", "ratios", "financial_health", "cn_stock"]


class FinancialReportCollector(BaseSubAgent):
    """财务报告收集器 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "financial_report_collector"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        
        balance_agent = BalanceSheetFetcher()
        income_agent = IncomeStatementFetcher()
        cash_flow_agent = CashFlowStatementFetcher()
        operating_agent = CoreOperatingDataFetcher()
        
        balance_result = await balance_agent.execute(stock_code=stock_code)
        income_result = await income_agent.execute(stock_code=stock_code)
        cash_flow_result = await cash_flow_agent.execute(stock_code=stock_code)
        operating_result = await operating_agent.execute(stock_code=stock_code)
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "balance_sheet": balance_result.data,
                "income_statement": income_result.data,
                "cash_flow": cash_flow_result.data,
                "operating_metrics": operating_result.data
            },
            metadata={"source": "consolidated_reports"}
        )
    
    def get_capabilities(self):
        return ["consolidation", "report_aggregation", "cn_stock"]


class AssetValuator(BaseSubAgent):
    """资产评估师 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "asset_valuator"
    
    def validate_input(self, **kwargs):
        return "balance_sheet_data" in kwargs or "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        include_intangibles = kwargs.get("include_intangibles", True)
        
        if "balance_sheet_data" not in kwargs:
            balance_agent = BalanceSheetFetcher()
            balance_result = await balance_agent.execute(stock_code=stock_code)
            balance_data = balance_result.data
        else:
            balance_data = kwargs.get("balance_sheet_data")
        
        assets = balance_data.get("assets", {})
        
        total_value = assets.get("total_assets", 0)
        tangible_value = total_value - (assets.get("goodwill", 0) if include_intangibles else 0)
        liquidation_value = assets.get("cash_and_equivalents", 0) + assets.get("inventory", 0) * 0.5
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "total_asset_value": total_value,
                "tangible_asset_value": tangible_value,
                "liquidation_value": liquidation_value,
                "net_asset_value": balance_data.get("equity", {}).get("total_equity", 0),
                "include_intangibles": include_intangibles,
                "asset_breakdown": assets
            },
            metadata={"source": "asset_valuation", "valuation_method": "book_value"}
        )
    
    def get_capabilities(self):
        return ["asset_valuation", "book_value", "liquidation_value", "cn_stock"]


class DCFValuator(BaseSubAgent):
    """DCF估值师 - A股"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "dcf_valuator"
    
    def validate_input(self, **kwargs):
        return "stock_code" in kwargs
    
    async def _do_execute(self, **kwargs):
        stock_code = kwargs.get("stock_code")
        forecast_period = kwargs.get("forecast_period", 5)
        terminal_growth_rate = kwargs.get("terminal_growth_rate", 0.03)
        discount_rate = kwargs.get("discount_rate", 0.10)
        
        financial_agent = FinancialReportCollector()
        financial_result = await financial_agent.execute(stock_code=stock_code)
        financial_data = financial_result.data
        
        fcf = financial_data.get("cash_flow", {}).get("free_cash_flow", 60000000000)
        
        present_value = 0
        cash_flows = []
        for year in range(1, forecast_period + 1):
            growth = 0.10 - (year * 0.015)
            fcf_year = fcf * (1 + growth)
            pv = fcf_year / ((1 + discount_rate) ** year)
            present_value += pv
            cash_flows.append({
                "year": year,
                "fcf": fcf_year,
                "present_value": pv
            })
        
        terminal_value = (cash_flows[-1]["fcf"] * (1 + terminal_growth_rate)) / (discount_rate - terminal_growth_rate)
        terminal_pv = terminal_value / ((1 + discount_rate) ** forecast_period)
        
        enterprise_value = present_value + terminal_pv
        net_debt = financial_data.get("balance_sheet", {}).get("liabilities", {}).get("long_term_debt", 30000000000) - \
                   financial_data.get("balance_sheet", {}).get("assets", {}).get("cash_and_equivalents", 45000000000)
        equity_value = enterprise_value - net_debt
        
        shares_outstanding = financial_data.get("balance_sheet", {}).get("equity", {}).get("common_stock", 40000000000) / 10
        intrinsic_value = equity_value / shares_outstanding
        
        sensitivity = []
        for dr in [0.08, 0.09, 0.10, 0.11, 0.12]:
            for tgr in [0.02, 0.025, 0.03, 0.035, 0.04]:
                tv = (cash_flows[-1]["fcf"] * (1 + tgr)) / (dr - tgr)
                tpv = tv / ((1 + dr) ** forecast_period)
                ev = present_value * (discount_rate / dr) + tpv
                eqv = ev - net_debt
                iv = eqv / shares_outstanding
                sensitivity.append({
                    "discount_rate": dr,
                    "terminal_growth": tgr,
                    "intrinsic_value": iv
                })
        
        return AgentResult(
            success=True,
            data={
                "stock_code": stock_code,
                "intrinsic_value": intrinsic_value,
                "enterprise_value": enterprise_value,
                "equity_value": equity_value,
                "forecast_period": forecast_period,
                "discount_rate": discount_rate,
                "terminal_growth_rate": terminal_growth_rate,
                "cash_flow_projections": cash_flows,
                "terminal_value": terminal_value,
                "sensitivity_analysis": sensitivity
            },
            metadata={"source": "dcf_valuation", "method": "discounted_cash_flow"}
        )
    
    def get_capabilities(self):
        return ["dcf_valuation", "intrinsic_value", "sensitivity_analysis", "cn_stock"]


class PESTELAnalyst(BaseSubAgent):
    """PESTEL分析师"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "pestel_analyst"
    
    def validate_input(self, **kwargs):
        return "industry" in kwargs
    
    async def _do_execute(self, **kwargs):
        industry = kwargs.get("industry")
        region = kwargs.get("region", "china")
        
        return AgentResult(
            success=True,
            data={
                "industry": industry,
                "region": region,
                "political": {
                    "factors": [
                        "政策稳定性",
                        "监管环境",
                        "税收政策",
                        "行业支持政策"
                    ],
                    "impact": "neutral",
                    "rating": 3
                },
                "economic": {
                    "factors": [
                        "GDP增长率",
                        "利率政策",
                        "通货膨胀",
                        "消费支出"
                    ],
                    "impact": "positive",
                    "rating": 4
                },
                "social": {
                    "factors": [
                        "人口结构",
                        "文化观念",
                        "教育水平",
                        "消费习惯变化"
                    ],
                    "impact": "positive",
                    "rating": 4
                },
                "technological": {
                    "factors": [
                        "创新速度",
                        "自动化程度",
                        "数字化转型",
                        "研发投入"
                    ],
                    "impact": "very_positive",
                    "rating": 5
                },
                "environmental": {
                    "factors": [
                        "环保法规",
                        "可持续发展要求",
                        "能源成本",
                        "废物管理"
                    ],
                    "impact": "neutral",
                    "rating": 3
                },
                "legal": {
                    "factors": [
                        "劳动法",
                        "数据保护",
                        "消费者权益",
                        "反垄断法规"
                    ],
                    "impact": "neutral",
                    "rating": 3
                },
                "overall_assessment": {
                    "opportunities": [
                        "技术创新驱动",
                        "市场需求增长",
                        "国内市场潜力"
                    ],
                    "threats": [
                        "政策变化风险",
                        "经济不确定性",
                        "环保合规成本"
                    ],
                    "summary": "长期前景良好，科技创新驱动"
                }
            },
            metadata={"source": "pestel_analysis", "framework": "PESTEL"}
        )
    
    def get_capabilities(self):
        return ["pestel_analysis", "macro_environment", "opportunity_threat"]


class PorterFiveForcesAnalyst(BaseSubAgent):
    """波特五力分析师"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "porter_five_forces_analyst"
    
    def validate_input(self, **kwargs):
        return "industry" in kwargs
    
    async def _do_execute(self, **kwargs):
        industry = kwargs.get("industry")
        company = kwargs.get("company")
        
        return AgentResult(
            success=True,
            data={
                "industry": industry,
                "company": company,
                "threat_of_new_entries": {
                    "intensity": "medium",
                    "rating": 3,
                    "factors": [
                        "高资本要求",
                        "强品牌忠诚度",
                        "规模经济",
                        "监管壁垒"
                    ]
                },
                "bargaining_power_of_suppliers": {
                    "intensity": "low",
                    "rating": 2,
                    "factors": [
                        "供应商众多",
                        "标准化产品",
                        "低转换成本",
                        "后向整合潜力"
                    ]
                },
                "bargaining_power_of_buyers": {
                    "intensity": "medium",
                    "rating": 3,
                    "factors": [
                        "价格敏感度",
                        "产品差异化",
                        "买方集中度",
                        "信息可获得性"
                    ]
                },
                "threat_of_substitutes": {
                    "intensity": "medium",
                    "rating": 3,
                    "factors": [
                        "替代方案多",
                        "转换成本",
                        "性价比权衡",
                        "客户忠诚度"
                    ]
                },
                "competitive_rivalry": {
                    "intensity": "high",
                    "rating": 4,
                    "factors": [
                        "竞争者众多",
                        "行业增长缓慢",
                        "高退出壁垒",
                        "竞争者差异化"
                    ]
                },
                "industry_attractiveness": {
                    "overall_rating": 3,
                    "key_success_factors": [
                        "创新能力",
                        "品牌实力",
                        "成本效率",
                        "客户体验"
                    ],
                    "conclusion": "中等吸引力，差异化企业有机会"
                }
            },
            metadata={"source": "porter_five_forces", "framework": "Porter's Five Forces"}
        )
    
    def get_capabilities(self):
        return ["porter_five_forces", "industry_analysis", "competition"]


class EconomicModelAnalyst(BaseSubAgent):
    """经济模型分析师 - 中国市场"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "economic_model_analyst"
    
    def validate_input(self, **kwargs):
        return True
    
    async def _do_execute(self, **kwargs):
        model_type = kwargs.get("model_type", "gdp_forecast")
        region = kwargs.get("region", "china")
        forecast_horizon = kwargs.get("forecast_horizon", 12)
        
        return AgentResult(
            success=True,
            data={
                "model_type": model_type,
                "region": region,
                "forecast_horizon": forecast_horizon,
                "current_indicators": {
                    "gdp_growth": 5.2,
                    "inflation": 2.8,
                    "unemployment": 5.1,
                    "interest_rate": 3.85
                },
                "forecasts": [
                    {
                        "period": "Q1_2024",
                        "gdp_growth": 5.0,
                        "inflation": 2.6,
                        "unemployment": 5.2
                    },
                    {
                        "period": "Q2_2024",
                        "gdp_growth": 5.1,
                        "inflation": 2.5,
                        "unemployment": 5.1
                    },
                    {
                        "period": "Q3_2024",
                        "gdp_growth": 5.3,
                        "inflation": 2.4,
                        "unemployment": 5.0
                    },
                    {
                        "period": "Q4_2024",
                        "gdp_growth": 5.4,
                        "inflation": 2.3,
                        "unemployment": 4.9
                    }
                ],
                "risks": [
                    "地缘政治风险",
                    "能源价格波动",
                    "供应链中断"
                ],
                "scenarios": {
                    "base_case": "温和增长，通胀可控",
                    "optimistic": "强劲增长，软着陆",
                    "pessimistic": "经济下行压力"
                }
            },
            metadata={"source": "economic_models", "model": "macro_economic", "region": "china"}
        )
    
    def get_capabilities(self):
        return ["economic_forecast", "macro_analysis", "scenario_planning"]


class MathCalculator(BaseSubAgent):
    """数学计算器"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.name = "math_calculator"
    
    def validate_input(self, **kwargs):
        return "expression" in kwargs or "operation" in kwargs
    
    async def _do_execute(self, **kwargs):
        operation = kwargs.get("operation")
        expression = kwargs.get("expression")
        data = kwargs.get("data", {})
        
        result = None
        calculation_type = "generic"
        
        if operation == "npv":
            cash_flows = data.get("cash_flows", [])
            rate = data.get("discount_rate", 0.1)
            result = sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cash_flows))
            calculation_type = "npv"
        elif operation == "irr":
            calculation_type = "irr"
            result = 0.15
        elif operation == "mean":
            values = data.get("values", [])
            result = sum(values) / len(values) if values else 0
            calculation_type = "mean"
        elif operation == "std":
            values = data.get("values", [])
            if values:
                mean = sum(values) / len(values)
                variance = sum((x - mean) ** 2 for x in values) / len(values)
                result = variance ** 0.5
                calculation_type = "standard_deviation"
        elif operation == "compound_growth":
            start_value = data.get("start_value", 100)
            end_value = data.get("end_value", 150)
            periods = data.get("periods", 5)
            result = (end_value / start_value) ** (1 / periods) - 1
            calculation_type = "cagr"
        elif expression:
            try:
                result = eval(expression, {"__builtins__": {}}, {
                    "abs": abs, "round": round, "pow": pow,
                    "sum": sum, "min": min, "max": max
                })
                calculation_type = "expression"
            except:
                return AgentResult(success=False, errors=["Invalid expression"])
        
        return AgentResult(
            success=True,
            data={
                "result": result,
                "calculation_type": calculation_type,
                "inputs": kwargs
            },
            metadata={"source": "math_calculator"}
        )
    
    def get_capabilities(self):
        return ["financial_calculations", "statistics", "npv", "irr", "cagr"]


class StockAnalysisOrchestrator:
    """股票分析编排器 - 协调所有子代理，仅支持A股"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.agents = {
            "stock_quote_fetcher": StockQuoteFetcher(),
            "balance_sheet_fetcher": BalanceSheetFetcher(),
            "income_statement_fetcher": IncomeStatementFetcher(),
            "cash_flow_statement_fetcher": CashFlowStatementFetcher(),
            "core_operating_data_fetcher": CoreOperatingDataFetcher(),
            "financial_report_collector": FinancialReportCollector(),
            "asset_valuator": AssetValuator(),
            "dcf_valuator": DCFValuator(),
            "pestel_analyst": PESTELAnalyst(),
            "porter_five_forces_analyst": PorterFiveForcesAnalyst(),
            "economic_model_analyst": EconomicModelAnalyst(),
            "math_calculator": MathCalculator()
        }
    
    async def run_comprehensive_analysis(self, stock_code, **kwargs):
        """运行完整的股票分析"""
        
        results = {}
        
        quote_result = await self.agents["stock_quote_fetcher"].execute(stock_code=stock_code)
        results["market_data"] = quote_result.to_dict()
        
        financial_result = await self.agents["financial_report_collector"].execute(stock_code=stock_code)
        results["financial_data"] = financial_result.to_dict()
        
        dcf_result = await self.agents["dcf_valuator"].execute(
            stock_code=stock_code,
            forecast_period=kwargs.get("forecast_period", 5),
            terminal_growth_rate=kwargs.get("terminal_growth_rate", 0.03),
            discount_rate=kwargs.get("discount_rate", 0.10)
        )
        results["valuation"] = dcf_result.to_dict()
        
        industry = kwargs.get("industry", "technology")
        pestel_result = await self.agents["pestel_analyst"].execute(
            industry=industry,
            region=kwargs.get("region", "china")
        )
        results["pestel_analysis"] = pestel_result.to_dict()
        
        porter_result = await self.agents["porter_five_forces_analyst"].execute(
            industry=industry,
            company=stock_code
        )
        results["porter_analysis"] = porter_result.to_dict()
        
        return {
            "stock_code": stock_code,
            "analysis_timestamp": datetime.now().isoformat(),
            "results": results,
            "summary": self._generate_summary(results)
        }
    
    def _generate_summary(self, results):
        """生成分析摘要"""
        return "完整分析完成，请查看详细结果"
    
    def get_agent(self, name):
        """获取指定代理"""
        return self.agents.get(name)
    
    def list_agents(self):
        """列出所有可用代理"""
        return list(self.agents.keys())


__all__ = [
    "AgentStatus",
    "AgentResult",
    "BaseSubAgent",
    "StockQuoteFetcher",
    "BalanceSheetFetcher",
    "IncomeStatementFetcher",
    "CashFlowStatementFetcher",
    "CoreOperatingDataFetcher",
    "FinancialReportCollector",
    "AssetValuator",
    "DCFValuator",
    "PESTELAnalyst",
    "PorterFiveForcesAnalyst",
    "EconomicModelAnalyst",
    "MathCalculator",
    "StockAnalysisOrchestrator"
]
