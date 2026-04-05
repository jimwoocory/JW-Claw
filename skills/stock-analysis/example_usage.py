"""
股票分析子代理使用示例

展示如何使用各个子代理进行股票分析
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_agents import (
    StockAnalysisOrchestrator,
    StockQuoteFetcher,
    BalanceSheetFetcher,
    IncomeStatementFetcher,
    CashFlowStatementFetcher,
    CoreOperatingDataFetcher,
    FinancialReportCollector,
    AssetValuator,
    DCFValuator,
    PESTELAnalyst,
    PorterFiveForcesAnalyst,
    EconomicModelAnalyst,
    MathCalculator
)


async def example_single_agents():
    """示例：单独使用各个子代理"""
    
    print("=" * 80)
    print("示例 1: 单独使用子代理")
    print("=" * 80)
    
    stock_code = "AAPL"
    
    print(f"\n--- 股票行情获取器 (StockQuoteFetcher) ---")
    quote_agent = StockQuoteFetcher()
    result = await quote_agent.execute(stock_code=stock_code)
    print(f"成功: {result.success}")
    if result.success:
        print(f"当前价格: ${result.data['current_price']}")
        print(f"涨跌幅: {result.data['change_percent']}%")
    
    print(f"\n--- 资产负债表获取器 (BalanceSheetFetcher) ---")
    balance_agent = BalanceSheetFetcher()
    result = await balance_agent.execute(stock_code=stock_code)
    print(f"成功: {result.success}")
    if result.success:
        print(f"总资产: ${result.data['assets']['total_assets']:,}")
        print(f"总负债: ${result.data['liabilities']['total_liabilities']:,}")
    
    print(f"\n--- 利润表获取器 (IncomeStatementFetcher) ---")
    income_agent = IncomeStatementFetcher()
    result = await income_agent.execute(stock_code=stock_code)
    print(f"成功: {result.success}")
    if result.success:
        print(f"营收: ${result.data['revenue']:,}")
        print(f"净利润: ${result.data['net_income']:,}")
    
    print(f"\n--- 现金流量表获取器 (CashFlowStatementFetcher) ---")
    cash_flow_agent = CashFlowStatementFetcher()
    result = await cash_flow_agent.execute(stock_code=stock_code)
    print(f"成功: {result.success}")
    if result.success:
        print(f"经营现金流: ${result.data['operating_cash_flow']:,}")
        print(f"自由现金流: ${result.data['free_cash_flow']:,}")
    
    print(f"\n--- 核心运营数据获取器 (CoreOperatingDataFetcher) ---")
    operating_agent = CoreOperatingDataFetcher()
    result = await operating_agent.execute(stock_code=stock_code)
    print(f"成功: {result.success}")
    if result.success:
        print(f"PE比率: {result.data['valuation']['pe_ratio']}")
        print(f"ROE: {result.data['profitability']['roe']:.2%}")
    
    print(f"\n--- 数学计算器 (MathCalculator) ---")
    math_agent = MathCalculator()
    result = await math_agent.execute(
        operation="npv",
        data={
            "cash_flows": [-100, 30, 40, 50, 60],
            "discount_rate": 0.1
        }
    )
    print(f"成功: {result.success}")
    if result.success:
        print(f"NPV计算结果: ${result.data['result']:.2f}")


async def example_financial_report_collector():
    """示例：使用财务报告收集器"""
    
    print("\n" + "=" * 80)
    print("示例 2: 财务报告收集器 (FinancialReportCollector)")
    print("=" * 80)
    
    stock_code = "AAPL"
    
    collector = FinancialReportCollector()
    result = await collector.execute(stock_code=stock_code)
    
    print(f"\n成功: {result.success}")
    if result.success:
        print(f"\n--- 整合的财务报告 ---")
        print(f"营收: ${result.data['income_statement']['revenue']:,}")
        print(f"净利润: ${result.data['income_statement']['net_income']:,}")
        print(f"总资产: ${result.data['balance_sheet']['assets']['total_assets']:,}")
        print(f"自由现金流: ${result.data['cash_flow']['free_cash_flow']:,}")
        print(f"PE比率: {result.data['operating_metrics']['valuation']['pe_ratio']}")


async def example_valuation():
    """示例：估值分析"""
    
    print("\n" + "=" * 80)
    print("示例 3: 估值分析")
    print("=" * 80)
    
    stock_code = "AAPL"
    
    print(f"\n--- 资产评估师 (AssetValuator) ---")
    asset_agent = AssetValuator()
    result = await asset_agent.execute(stock_code=stock_code, include_intangibles=True)
    print(f"成功: {result.success}")
    if result.success:
        print(f"总资产价值: ${result.data['total_asset_value']:,}")
        print(f"有形资产价值: ${result.data['tangible_asset_value']:,}")
        print(f"净资产价值: ${result.data['net_asset_value']:,}")
    
    print(f"\n--- DCF估值师 (DCFValuator) ---")
    dcf_agent = DCFValuator()
    result = await dcf_agent.execute(
        stock_code=stock_code,
        forecast_period=5,
        terminal_growth_rate=0.03,
        discount_rate=0.10
    )
    print(f"成功: {result.success}")
    if result.success:
        print(f"内在价值: ${result.data['intrinsic_value']:.2f}")
        print(f"企业价值: ${result.data['enterprise_value']:,}")
        print(f"预测期: {result.data['forecast_period']}年")
        print(f"折现率: {result.data['discount_rate']:.1%}")


async def example_strategic_analysis():
    """示例：战略分析"""
    
    print("\n" + "=" * 80)
    print("示例 4: 战略分析")
    print("=" * 80)
    
    industry = "technology"
    
    print(f"\n--- PESTEL分析师 (PESTELAnalyst) ---")
    pestel_agent = PESTELAnalyst()
    result = await pestel_agent.execute(industry=industry, region="global")
    print(f"成功: {result.success}")
    if result.success:
        print(f"行业: {result.data['industry']}")
        print(f"政治影响: {result.data['political']['impact']}")
        print(f"经济影响: {result.data['economic']['impact']}")
        print(f"技术影响: {result.data['technological']['impact']}")
        print(f"机会: {', '.join(result.data['overall_assessment']['opportunities'])}")
    
    print(f"\n--- 波特五力分析师 (PorterFiveForcesAnalyst) ---")
    porter_agent = PorterFiveForcesAnalyst()
    result = await porter_agent.execute(industry=industry, company="AAPL")
    print(f"成功: {result.success}")
    if result.success:
        print(f"新进入者威胁: {result.data['threat_of_new_entries']['intensity']}")
        print(f"供应商议价能力: {result.data['bargaining_power_of_suppliers']['intensity']}")
        print(f"购买者议价能力: {result.data['bargaining_power_of_buyers']['intensity']}")
        print(f"替代品威胁: {result.data['threat_of_substitutes']['intensity']}")
        print(f"同业竞争: {result.data['competitive_rivalry']['intensity']}")
        print(f"行业吸引力评分: {result.data['industry_attractiveness']['overall_rating']}/5")
    
    print(f"\n--- 经济模型分析师 (EconomicModelAnalyst) ---")
    economic_agent = EconomicModelAnalyst()
    result = await economic_agent.execute(model_type="gdp_forecast", forecast_horizon=4)
    print(f"成功: {result.success}")
    if result.success:
        print(f"当前GDP增长: {result.data['current_indicators']['gdp_growth']}%")
        print(f"当前通胀: {result.data['current_indicators']['inflation']}%")
        print(f"预测:")
        for forecast in result.data['forecasts']:
            print(f"  {forecast['period']}: GDP {forecast['gdp_growth']}%, 通胀 {forecast['inflation']}%")


async def example_orchestrator():
    """示例：使用编排器运行完整分析"""
    
    print("\n" + "=" * 80)
    print("示例 5: 完整分析编排器 (StockAnalysisOrchestrator)")
    print("=" * 80)
    
    stock_code = "AAPL"
    
    orchestrator = StockAnalysisOrchestrator()
    
    print(f"\n可用代理: {', '.join(orchestrator.list_agents())}")
    
    print(f"\n正在运行 {stock_code} 的完整分析...")
    analysis_result = await orchestrator.run_comprehensive_analysis(
        stock_code=stock_code,
        industry="technology",
        region="global",
        forecast_period=5,
        terminal_growth_rate=0.03,
        discount_rate=0.10
    )
    
    print(f"\n分析完成!")
    print(f"股票代码: {analysis_result['stock_code']}")
    print(f"分析时间: {analysis_result['analysis_timestamp']}")
    
    print(f"\n--- 市场数据 ---")
    market_data = analysis_result['results']['market_data']
    if market_data['success']:
        print(f"当前价格: ${market_data['data']['current_price']}")
        print(f"市值: ${market_data['data']['market_cap']:,}")
    
    print(f"\n--- 估值结果 ---")
    valuation = analysis_result['results']['valuation']
    if valuation['success']:
        print(f"内在价值: ${valuation['data']['intrinsic_value']:.2f}")
    
    print(f"\n--- 摘要 ---")
    print(analysis_result['summary'])


async def main():
    """运行所有示例"""
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "股票分析子代理系统 - 使用示例" + " " * 24 + "║")
    print("╚" + "=" * 78 + "╝")
    
    try:
        await example_single_agents()
        await example_financial_report_collector()
        await example_valuation()
        await example_strategic_analysis()
        await example_orchestrator()
        
        print("\n" + "=" * 80)
        print("所有示例运行完成!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
