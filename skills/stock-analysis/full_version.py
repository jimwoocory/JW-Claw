#!/usr/bin/env python3
"""
完整版 A 股股票推荐系统 - 完整功能版
使用完整的子代理系统进行深度分析
"""

import asyncio
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_agents import (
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
    MathCalculator,
    StockAnalysisOrchestrator
)


class StockAnalyzer:
    """完整的股票分析器"""
    
    def __init__(self):
        self.quote_agent = StockQuoteFetcher()
        self.balance_agent = BalanceSheetFetcher()
        self.income_agent = IncomeStatementFetcher()
        self.cash_flow_agent = CashFlowStatementFetcher()
        self.operating_agent = CoreOperatingDataFetcher()
        self.financial_collector = FinancialReportCollector()
        self.asset_valuator = AssetValuator()
        self.dcf_valuator = DCFValuator()
        self.pestel_analyst = PESTELAnalyst()
        self.porter_analyst = PorterFiveForcesAnalyst()
        self.economic_analyst = EconomicModelAnalyst()
        self.math_calculator = MathCalculator()
        self.orchestrator = StockAnalysisOrchestrator()
    
    async def analyze_stock(self, stock_code, stock_name, industry="消费"):
        """深度分析单支股票"""
        
        print(f"\n{'='*80}")
        print(f"正在深度分析: {stock_code} - {stock_name}")
        print(f"{'='*80}")
        
        quote_result = await self.quote_agent.execute(stock_code=stock_code)
        print(f"  [1/10] 获取行情数据... {'✓' if quote_result.success else '✗'}")
        
        balance_result = await self.balance_agent.execute(stock_code=stock_code)
        print(f"  [2/10] 获取资产负债表... {'✓' if balance_result.success else '✗'}")
        
        income_result = await self.income_agent.execute(stock_code=stock_code)
        print(f"  [3/10] 获取利润表... {'✓' if income_result.success else '✗'}")
        
        cash_flow_result = await self.cash_flow_agent.execute(stock_code=stock_code)
        print(f"  [4/10] 获取现金流量表... {'✓' if cash_flow_result.success else '✗'}")
        
        operating_result = await self.operating_agent.execute(stock_code=stock_code)
        print(f"  [5/10] 获取核心运营指标... {'✓' if operating_result.success else '✗'}")
        
        asset_result = await self.asset_valuator.execute(stock_code=stock_code)
        print(f"  [6/10] 资产评估... {'✓' if asset_result.success else '✗'}")
        
        dcf_result = await self.dcf_valuator.execute(stock_code=stock_code)
        print(f"  [7/10] DCF估值... {'✓' if dcf_result.success else '✗'}")
        
        pestel_result = await self.pestel_analyst.execute(industry=industry, region="china")
        print(f"  [8/10] PESTEL宏观分析... {'✓' if pestel_result.success else '✗'}")
        
        porter_result = await self.porter_analyst.execute(industry=industry, company=stock_name)
        print(f"  [9/10] 波特五力分析... {'✓' if porter_result.success else '✗'}")
        
        economic_result = await self.economic_analyst.execute(region="china")
        print(f"  [10/10] 宏观经济分析... {'✓' if economic_result.success else '✗'}")
        
        score = self.calculate_score(
            quote_result,
            operating_result,
            dcf_result,
            asset_result,
            balance_result,
            income_result,
            cash_flow_result
        )
        
        return {
            "code": stock_code,
            "name": stock_name,
            "industry": industry,
            "score": score,
            "quote": quote_result.data if quote_result.success else None,
            "operating": operating_result.data if operating_result.success else None,
            "dcf": dcf_result.data if dcf_result.success else None,
            "asset": asset_result.data if asset_result.success else None,
            "balance": balance_result.data if balance_result.success else None,
            "income": income_result.data if income_result.success else None,
            "cash_flow": cash_flow_result.data if cash_flow_result.success else None,
            "pestel": pestel_result.data if pestel_result.success else None,
            "porter": porter_result.data if porter_result.success else None,
            "economic": economic_result.data if economic_result.success else None,
            "timestamp": datetime.now().isoformat()
        }
    
    def calculate_score(self, quote_result, operating_result, dcf_result, 
                       asset_result, balance_result, income_result, cash_flow_result):
        """计算综合评分 (满分 200)"""
        
        score = 0
        reasons = []
        
        if quote_result.success:
            price_change = quote_result.data['change_percent']
            if price_change &gt; 2:
                score += 20
                reasons.append(f"价格强势上涨 {price_change}% +20")
            elif price_change &gt; 0:
                score += 15
                reasons.append(f"价格温和上涨 {price_change}% +15")
            elif price_change &gt; -1:
                score += 10
                reasons.append(f"价格小幅整理 +10")
        
        if operating_result.success:
            valuation = operating_result.data['valuation']
            profitability = operating_result.data['profitability']
            financial_health = operating_result.data['financial_health']
            growth = operating_result.data['growth']
            
            if valuation['pe_ratio'] &lt; 20:
                score += 20
                reasons.append(f"PE {valuation['pe_ratio']:.1f} 估值极低 +20")
            elif valuation['pe_ratio'] &lt; 30:
                score += 15
                reasons.append(f"PE {valuation['pe_ratio']:.1f} 估值合理 +15")
            elif valuation['pe_ratio'] &lt; 40:
                score += 10
                reasons.append(f"PE {valuation['pe_ratio']:.1f} 估值偏高 +10")
            
            if profitability['roe'] &gt; 0.25:
                score += 25
                reasons.append(f"ROE {profitability['roe']:.1%} 盈利能力极强 +25")
            elif profitability['roe'] &gt; 0.18:
                score += 20
                reasons.append(f"ROE {profitability['roe']:.1%} 盈利能力很强 +20")
            elif profitability['roe'] &gt; 0.12:
                score += 15
                reasons.append(f"ROE {profitability['roe']:.1%} 盈利能力良好 +15")
            
            if profitability['gross_margin'] &gt; 0.5:
                score += 15
                reasons.append(f"毛利率 {profitability['gross_margin']:.1%} 极高 +15")
            elif profitability['gross_margin'] &gt; 0.35:
                score += 12
                reasons.append(f"毛利率 {profitability['gross_margin']:.1%} 很高 +12")
            elif profitability['gross_margin'] &gt; 0.25:
                score += 10
                reasons.append(f"毛利率 {profitability['gross_margin']:.1%} 良好 +10")
            
            if financial_health['current_ratio'] &gt; 2.5:
                score += 15
                reasons.append(f"流动比率 {financial_health['current_ratio']} 财务极健康 +15")
            elif financial_health['current_ratio'] &gt; 1.8:
                score += 12
                reasons.append(f"流动比率 {financial_health['current_ratio']} 财务很健康 +12")
            elif financial_health['current_ratio'] &gt; 1.2:
                score += 10
                reasons.append(f"流动比率 {financial_health['current_ratio']} 财务健康 +10")
            
            if growth['revenue_growth'] &gt; 0.20:
                score += 15
                reasons.append(f"营收增长 {growth['revenue_growth']:.1%} 高速 +15")
            elif growth['revenue_growth'] &gt; 0.12:
                score += 12
                reasons.append(f"营收增长 {growth['revenue_growth']:.1%} 快速 +12")
            elif growth['revenue_growth'] &gt; 0.06:
                score += 10
                reasons.append(f"营收增长 {growth['revenue_growth']:.1%} 稳健 +10")
        
        if dcf_result.success:
            intrinsic_value = dcf_result.data['intrinsic_value']
            current_price = quote_result.data['current_price'] if quote_result.success else 50
            
            upside = (intrinsic_value - current_price) / current_price
            if upside &gt; 0.5:
                score += 20
                reasons.append(f"DCF上涨空间 {upside:.1%} 极大 +20")
            elif upside &gt; 0.3:
                score += 15
                reasons.append(f"DCF上涨空间 {upside:.1%} 很大 +15")
            elif upside &gt; 0.1:
                score += 10
                reasons.append(f"DCF上涨空间 {upside:.1%} 不错 +10")
        
        if asset_result.success:
            net_asset = asset_result.data['net_asset_value']
            if quote_result.success:
                pb_ratio = quote_result.data['current_price'] / (net_asset / 1000000000)
                if pb_ratio &lt; 3:
                    score += 10
                    reasons.append(f"PB估值合理 +10")
        
        return {
            "total": min(score, 200),
            "reasons": reasons
        }


def print_stock_detail(stock_data, rank):
    """打印单支股票的详细分析"""
    
    code = stock_data['code']
    name = stock_data['name']
    industry = stock_data['industry']
    score_data = stock_data['score']
    total_score = score_data['total']
    
    print(f"\n{'='*80}")
    print(f"【#{rank}】 {code} - {name} ({industry})")
    print(f"{'='*80}")
    print(f"综合评分: {total_score}/200")
    
    rating = "强烈推荐 ⭐⭐⭐⭐⭐" if total_score &gt;= 160 else \
             "推荐 ⭐⭐⭐⭐" if total_score &gt;= 130 else \
             "谨慎推荐 ⭐⭐⭐" if total_score &gt;= 100 else \
             "观望 ⭐⭐" if total_score &gt;= 70 else "规避 ⭐"
    print(f"投资评级: {rating}")
    
    print(f"\n📊 评分明细:")
    for reason in score_data['reasons']:
        print(f"   • {reason}")
    
    if stock_data['quote']:
        q = stock_data['quote']
        print(f"\n💰 行情数据:")
        print(f"   当前价格: CNY {q['current_price']:.2f}")
        print(f"   涨跌幅: {q['change_percent']:+.2f}%")
        print(f"   成交量: {q['volume']:,}")
        print(f"   市值: CNY {q['market_cap']:,}")
    
    if stock_data['operating']:
        o = stock_data['operating']
        print(f"\n📈 核心指标:")
        print(f"   估值: PE {o['valuation']['pe_ratio']:.1f}, PB {o['valuation']['pb_ratio']:.1f}")
        print(f"   盈利: ROE {o['profitability']['roe']:.1%}, 毛利率 {o['profitability']['gross_margin']:.1%}")
        print(f"   增长: 营收 {o['growth']['revenue_growth']:.1%}, 利润 {o['growth']['earnings_growth']:.1%}")
        print(f"   健康: 流动比率 {o['financial_health']['current_ratio']}, 资产负债率 {o['financial_health']['debt_equity']:.2f}")
    
    if stock_data['dcf']:
        d = stock_data['dcf']
        print(f"\n💎 估值分析:")
        print(f"   内在价值: CNY {d['intrinsic_value']:.2f}")
        print(f"   预测期: {d['forecast_period']}年")
        print(f"   折现率: {d['discount_rate']:.1%}")
    
    if stock_data['pestel']:
        p = stock_data['pestel']
        print(f"\n🌍 宏观环境 (PESTEL):")
        print(f"   政治: {p['political']['impact']} (评级 {p['political']['rating']}/5)")
        print(f"   经济: {p['economic']['impact']} (评级 {p['economic']['rating']}/5)")
        print(f"   社会: {p['social']['impact']} (评级 {p['social']['rating']}/5)")
        print(f"   技术: {p['technological']['impact']} (评级 {p['technological']['rating']}/5)")
        print(f"   环境: {p['environmental']['impact']} (评级 {p['environmental']['rating']}/5)")
        print(f"   法律: {p['legal']['impact']} (评级 {p['legal']['rating']}/5)")
        
        if p['overall_assessment']['opportunities']:
            print(f"   机会: {', '.join(p['overall_assessment']['opportunities'][:2])}")
        if p['overall_assessment']['threats']:
            print(f"   风险: {', '.join(p['overall_assessment']['threats'][:2])}")
    
    if stock_data['porter']:
        pf = stock_data['porter']
        print(f"\n🏭 行业竞争 (波特五力):")
        print(f"   新进入者威胁: {pf['threat_of_new_entries']['intensity']} ({pf['threat_of_new_entries']['rating']}/5)")
        print(f"   供应商议价: {pf['bargaining_power_of_suppliers']['intensity']} ({pf['bargaining_power_of_suppliers']['rating']}/5)")
        print(f"   购买者议价: {pf['bargaining_power_of_buyers']['intensity']} ({pf['bargaining_power_of_buyers']['rating']}/5)")
        print(f"   替代品威胁: {pf['threat_of_substitutes']['intensity']} ({pf['threat_of_substitutes']['rating']}/5)")
        print(f"   同业竞争: {pf['competitive_rivalry']['intensity']} ({pf['competitive_rivalry']['rating']}/5)")
        print(f"   行业吸引力: {pf['industry_attractiveness']['overall_rating']}/5")
    
    print(f"\n⏰ 分析时间: {stock_data['timestamp']}")


async def main():
    """主函数"""
    
    print("╔" + "="*78 + "╗")
    print("║" + " "*25 + "完整版 A 股股票推荐系统" + " "*28 + "║")
    print("║" + " "*18 + "深度分析 · 多维度评分 · 投资评级" + " "*21 + "║")
    print("╚" + "="*78 + "╝")
    
    stocks_to_analyze = [
        ("600519", "贵州茅台", "消费"),
        ("000858", "五粮液", "消费"),
        ("002594", "比亚迪", "新能源"),
        ("300750", "宁德时代", "新能源"),
        ("601318", "中国平安", "金融"),
        ("600036", "招商银行", "金融"),
        ("601899", "紫金矿业", "有色"),
        ("000001", "平安银行", "金融"),
        ("601888", "中国中免", "消费"),
        ("600900", "长江电力", "公用事业")
    ]
    
    analyzer = StockAnalyzer()
    
    print(f"\n📋 待分析股票池 ({len(stocks_to_analyze)} 支):")
    for i, (code, name, industry) in enumerate(stocks_to_analyze, 1):
        print(f"   {i}. {code} - {name} ({industry})")
    
    print(f"\n🚀 开始深度分析...")
    
    results = []
    for code, name, industry in stocks_to_analyze:
        try:
            result = await analyzer.analyze_stock(code, name, industry)
            results.append(result)
        except Exception as e:
            print(f"\n❌ 分析 {code} 时出错: {e}")
    
    print(f"\n{'='*80}")
    print("分析完成!")
    print(f"{'='*80}")
    
    sorted_results = sorted(results, key=lambda x: x['score']['total'], reverse=True)
    
    print(f"\n🏆 TOP 5 推荐 (按综合评分排序):")
    for i, stock in enumerate(sorted_results[:5], 1):
        total_score = stock['score']['total']
        rating = "⭐⭐⭐⭐⭐" if total_score &gt;= 160 else \
                 "⭐⭐⭐⭐" if total_score &gt;= 130 else \
                 "⭐⭐⭐" if total_score &gt;= 100 else \
                 "⭐⭐" if total_score &gt;= 70 else "⭐"
        print(f"  {i}. {stock['code']} - {stock['name']} | 评分: {total_score}/200 | {rating}")
    
    print(f"\n📊 详细分析报告:")
    for i, stock in enumerate(sorted_results[:5], 1):
        print_stock_detail(stock, i)
    
    print(f"\n{'='*80}")
    print("⚠️  风险提示:")
    print("   1. 本分析仅供参考，不构成投资建议")
    print("   2. 股市有风险，投资需谨慎")
    print("   3. 过往业绩不代表未来表现")
    print("   4. 请做好风险管理，设置止损止盈")
    print("   5. 建议分散投资，不要重仓单一股票")
    print(f"{'='*80}")


if __name__ == "__main__":
    asyncio.run(main())
