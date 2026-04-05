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
        
        print()
        print('='*80)
        print('正在深度分析: ' + stock_code + ' - ' + stock_name)
        print('='*80)
        
        quote_result = await self.quote_agent.execute(stock_code=stock_code)
        print('  [1/10] 获取行情数据... ' + ('OK' if quote_result.success else 'FAIL'))
        
        balance_result = await self.balance_agent.execute(stock_code=stock_code)
        print('  [2/10] 获取资产负债表... ' + ('OK' if balance_result.success else 'FAIL'))
        
        income_result = await self.income_agent.execute(stock_code=stock_code)
        print('  [3/10] 获取利润表... ' + ('OK' if income_result.success else 'FAIL'))
        
        cash_flow_result = await self.cash_flow_agent.execute(stock_code=stock_code)
        print('  [4/10] 获取现金流量表... ' + ('OK' if cash_flow_result.success else 'FAIL'))
        
        operating_result = await self.operating_agent.execute(stock_code=stock_code)
        print('  [5/10] 获取核心运营指标... ' + ('OK' if operating_result.success else 'FAIL'))
        
        asset_result = await self.asset_valuator.execute(stock_code=stock_code)
        print('  [6/10] 资产评估... ' + ('OK' if asset_result.success else 'FAIL'))
        
        dcf_result = await self.dcf_valuator.execute(stock_code=stock_code)
        print('  [7/10] DCF估值... ' + ('OK' if dcf_result.success else 'FAIL'))
        
        pestel_result = await self.pestel_analyst.execute(industry=industry, region="china")
        print('  [8/10] PESTEL宏观分析... ' + ('OK' if pestel_result.success else 'FAIL'))
        
        porter_result = await self.porter_analyst.execute(industry=industry, company=stock_name)
        print('  [9/10] 波特五力分析... ' + ('OK' if porter_result.success else 'FAIL'))
        
        economic_result = await self.economic_analyst.execute(region="china")
        print('  [10/10] 宏观经济分析... ' + ('OK' if economic_result.success else 'FAIL'))
        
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
            if price_change > 2:
                score = score + 20
                reasons.append('价格强势上涨 ' + str(price_change) + '% +20')
            elif price_change > 0:
                score = score + 15
                reasons.append('价格温和上涨 ' + str(price_change) + '% +15')
            elif price_change > -1:
                score = score + 10
                reasons.append('价格小幅整理 +10')
        
        if operating_result.success:
            valuation = operating_result.data['valuation']
            profitability = operating_result.data['profitability']
            financial_health = operating_result.data['financial_health']
            growth = operating_result.data['growth']
            
            if valuation['pe_ratio'] < 20:
                score = score + 20
                reasons.append('PE ' + str(round(valuation['pe_ratio'], 1)) + ' 估值极低 +20')
            elif valuation['pe_ratio'] < 30:
                score = score + 15
                reasons.append('PE ' + str(round(valuation['pe_ratio'], 1)) + ' 估值合理 +15')
            elif valuation['pe_ratio'] < 40:
                score = score + 10
                reasons.append('PE ' + str(round(valuation['pe_ratio'], 1)) + ' 估值偏高 +10')
            
            if profitability['roe'] > 0.25:
                score = score + 25
                reasons.append('ROE ' + str(round(profitability['roe'] * 100, 1)) + '% 盈利能力极强 +25')
            elif profitability['roe'] > 0.18:
                score = score + 20
                reasons.append('ROE ' + str(round(profitability['roe'] * 100, 1)) + '% 盈利能力很强 +20')
            elif profitability['roe'] > 0.12:
                score = score + 15
                reasons.append('ROE ' + str(round(profitability['roe'] * 100, 1)) + '% 盈利能力良好 +15')
            
            if profitability['gross_margin'] > 0.5:
                score = score + 15
                reasons.append('毛利率 ' + str(round(profitability['gross_margin'] * 100, 1)) + '% 极高 +15')
            elif profitability['gross_margin'] > 0.35:
                score = score + 12
                reasons.append('毛利率 ' + str(round(profitability['gross_margin'] * 100, 1)) + '% 很高 +12')
            elif profitability['gross_margin'] > 0.25:
                score = score + 10
                reasons.append('毛利率 ' + str(round(profitability['gross_margin'] * 100, 1)) + '% 良好 +10')
            
            if financial_health['current_ratio'] > 2.5:
                score = score + 15
                reasons.append('流动比率 ' + str(financial_health['current_ratio']) + ' 财务极健康 +15')
            elif financial_health['current_ratio'] > 1.8:
                score = score + 12
                reasons.append('流动比率 ' + str(financial_health['current_ratio']) + ' 财务很健康 +12')
            elif financial_health['current_ratio'] > 1.2:
                score = score + 10
                reasons.append('流动比率 ' + str(financial_health['current_ratio']) + ' 财务健康 +10')
            
            if growth['revenue_growth'] > 0.20:
                score = score + 15
                reasons.append('营收增长 ' + str(round(growth['revenue_growth'] * 100, 1)) + '% 高速 +15')
            elif growth['revenue_growth'] > 0.12:
                score = score + 12
                reasons.append('营收增长 ' + str(round(growth['revenue_growth'] * 100, 1)) + '% 快速 +12')
            elif growth['revenue_growth'] > 0.06:
                score = score + 10
                reasons.append('营收增长 ' + str(round(growth['revenue_growth'] * 100, 1)) + '% 稳健 +10')
        
        if dcf_result.success:
            intrinsic_value = dcf_result.data['intrinsic_value']
            current_price = quote_result.data['current_price'] if quote_result.success else 50
            
            upside = (intrinsic_value - current_price) / current_price
            if upside > 0.5:
                score = score + 20
                reasons.append('DCF上涨空间 ' + str(round(upside * 100, 1)) + '% 极大 +20')
            elif upside > 0.3:
                score = score + 15
                reasons.append('DCF上涨空间 ' + str(round(upside * 100, 1)) + '% 很大 +15')
            elif upside > 0.1:
                score = score + 10
                reasons.append('DCF上涨空间 ' + str(round(upside * 100, 1)) + '% 不错 +10')
        
        if asset_result.success:
            net_asset = asset_result.data['net_asset_value']
            if quote_result.success:
                pb_ratio = quote_result.data['current_price'] / (net_asset / 1000000000)
                if pb_ratio < 3:
                    score = score + 10
                    reasons.append('PB估值合理 +10')
        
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
    
    print()
    print('='*80)
    print('[#' + str(rank) + '] ' + code + ' - ' + name + ' (' + industry + ')')
    print('='*80)
    print('综合评分: ' + str(total_score) + '/200')
    
    if total_score >= 160:
        rating = '强烈推荐'
    elif total_score >= 130:
        rating = '推荐'
    elif total_score >= 100:
        rating = '谨慎推荐'
    elif total_score >= 70:
        rating = '观望'
    else:
        rating = '规避'
    print('投资评级: ' + rating)
    
    print()
    print('评分明细:')
    for reason in score_data['reasons']:
        print('   - ' + reason)
    
    if stock_data['quote']:
        q = stock_data['quote']
        print()
        print('行情数据:')
        print('   当前价格: CNY ' + str(round(q['current_price'], 2)))
        print('   涨跌幅: ' + str(round(q['change_percent'], 2)) + '%')
        print('   成交量: ' + str(q['volume']))
        print('   市值: CNY ' + str(q['market_cap']))
    
    if stock_data['operating']:
        o = stock_data['operating']
        print()
        print('核心指标:')
        print('   估值: PE ' + str(round(o['valuation']['pe_ratio'], 1)) + ', PB ' + str(round(o['valuation']['pb_ratio'], 1)))
        print('   盈利: ROE ' + str(round(o['profitability']['roe'] * 100, 1)) + '%, 毛利率 ' + str(round(o['profitability']['gross_margin'] * 100, 1)) + '%')
        print('   增长: 营收 ' + str(round(o['growth']['revenue_growth'] * 100, 1)) + '%, 利润 ' + str(round(o['growth']['earnings_growth'] * 100, 1)) + '%')
        print('   健康: 流动比率 ' + str(o['financial_health']['current_ratio']) + ', 资产负债率 ' + str(round(o['financial_health']['debt_equity'], 2)))
    
    if stock_data['dcf']:
        d = stock_data['dcf']
        print()
        print('估值分析:')
        print('   内在价值: CNY ' + str(round(d['intrinsic_value'], 2)))
        print('   预测期: ' + str(d['forecast_period']) + '年')
        print('   折现率: ' + str(round(d['discount_rate'] * 100, 1)) + '%')
    
    print()
    print('分析时间: ' + stock_data['timestamp'])


async def main():
    """主函数"""
    
    print('='*80)
    print('完整版 A 股股票推荐系统')
    print('='*80)
    
    stocks_to_analyze = [
        ('600519', '贵州茅台', '消费'),
        ('000858', '五粮液', '消费'),
        ('002594', '比亚迪', '新能源'),
        ('300750', '宁德时代', '新能源'),
        ('601318', '中国平安', '金融'),
        ('600036', '招商银行', '金融'),
        ('601899', '紫金矿业', '有色'),
        ('000001', '平安银行', '金融'),
        ('601888', '中国中免', '消费'),
        ('600900', '长江电力', '公用事业')
    ]
    
    analyzer = StockAnalyzer()
    
    print()
    print('待分析股票池 (' + str(len(stocks_to_analyze)) + ' 支):')
    for i, (code, name, industry) in enumerate(stocks_to_analyze, 1):
        print('   ' + str(i) + '. ' + code + ' - ' + name + ' (' + industry + ')')
    
    print()
    print('开始深度分析...')
    
    results = []
    for code, name, industry in stocks_to_analyze:
        try:
            result = await analyzer.analyze_stock(code, name, industry)
            results.append(result)
        except Exception as e:
            print()
            print('分析 ' + code + ' 时出错: ' + str(e))
    
    print()
    print('='*80)
    print('分析完成!')
    print('='*80)
    
    sorted_results = sorted(results, key=lambda x: x['score']['total'], reverse=True)
    
    print()
    print('TOP 5 推荐 (按综合评分排序):')
    for i, stock in enumerate(sorted_results[:5], 1):
        total_score = stock['score']['total']
        if total_score >= 160:
            rating = '*****'
        elif total_score >= 130:
            rating = '****'
        elif total_score >= 100:
            rating = '***'
        elif total_score >= 70:
            rating = '**'
        else:
            rating = '*'
        print('  ' + str(i) + '. ' + stock['code'] + ' - ' + stock['name'] + ' | 评分: ' + str(total_score) + '/200 | ' + rating)
    
    print()
    print('详细分析报告:')
    for i, stock in enumerate(sorted_results[:5], 1):
        print_stock_detail(stock, i)
    
    print()
    print('='*80)
    print('风险提示:')
    print('   1. 本分析仅供参考，不构成投资建议')
    print('   2. 股市有风险，投资需谨慎')
    print('   3. 过往业绩不代表未来表现')
    print('   4. 请做好风险管理，设置止损止盈')
    print('   5. 建议分散投资，不要重仓单一股票')
    print('='*80)


if __name__ == "__main__":
    asyncio.run(main())
