"""
短线股票推荐测试
使用股票分析子代理系统进行短线选股
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_agents import (
    StockQuoteFetcher,
    CoreOperatingDataFetcher,
    DCFValuator,
    MathCalculator,
    StockAnalysisOrchestrator
)


async def analyze_stock(stock_code, stock_name):
    """分析单支股票"""
    
    quote_agent = StockQuoteFetcher()
    operating_agent = CoreOperatingDataFetcher()
    dcf_agent = DCFValuator()
    
    quote_result = await quote_agent.execute(stock_code=stock_code)
    operating_result = await operating_agent.execute(stock_code=stock_code)
    dcf_result = await dcf_agent.execute(stock_code=stock_code)
    
    score = 0
    reasons = []
    
    if quote_result.success:
        price_change = quote_result.data['change_percent']
        if price_change > 0:
            score += 15
            reasons.append("近期上涨 " + str(price_change) + "%")
        elif price_change > -2:
            score += 10
            reasons.append("小幅调整中")
    
    if operating_result.success:
        valuation = operating_result.data['valuation']
        profitability = operating_result.data['profitability']
        financial_health = operating_result.data['financial_health']
        
        if valuation['pe_ratio'] < 30:
            score += 20
            reasons.append("PE " + str(round(valuation['pe_ratio'], 2)) + " 估值合理")
        
        if profitability['roe'] > 0.15:
            score += 25
            reasons.append("ROE " + str(round(profitability['roe'] * 100, 1)) + "% 盈利能力强")
        
        if profitability['gross_margin'] > 0.3:
            score += 15
            reasons.append("毛利率 " + str(round(profitability['gross_margin'] * 100, 1)) + "%")
        
        if financial_health['current_ratio'] > 1.5:
            score += 10
            reasons.append("流动比率 " + str(financial_health['current_ratio']) + " 财务健康")
    
    if dcf_result.success:
        intrinsic_value = dcf_result.data['intrinsic_value']
        current_price = quote_result.data['current_price'] if quote_result.success else 100
        
        if intrinsic_value > current_price * 1.1:
            score += 15
            reasons.append("DCF估值 $" + str(round(intrinsic_value, 2)) + " 有上涨空间")
    
    return {
        "code": stock_code,
        "name": stock_name,
        "score": score,
        "reasons": reasons,
        "current_price": quote_result.data['current_price'] if quote_result.success else None,
        "valuation": operating_result.data['valuation'] if operating_result.success else None,
        "profitability": operating_result.data['profitability'] if operating_result.success else None
    }


async def main():
    """主函数 - 短线股票推荐"""
    
    print("=" * 70)
    print("短线股票推荐系统")
    print("=" * 70)
    print()
    
    stocks_to_analyze = [
        ("AAPL", "Apple Inc. 苹果公司"),
        ("MSFT", "Microsoft Corp. 微软"),
        ("GOOGL", "Alphabet Inc. 谷歌"),
        ("AMZN", "Amazon.com Inc. 亚马逊"),
        ("NVDA", "NVIDIA Corp. 英伟达"),
        ("TSLA", "Tesla Inc. 特斯拉"),
        ("META", "Meta Platforms Meta"),
        ("JPM", "JPMorgan Chase 摩根大通")
    ]
    
    print("正在分析", len(stocks_to_analyze), "支候选股票...")
    print()
    
    results = []
    for code, name in stocks_to_analyze:
        print("  分析", code, "-", name, "...", end=" ", flush=True)
        result = await analyze_stock(code, name)
        results.append(result)
        print("得分:", result['score'])
    
    print()
    print("=" * 70)
    print("分析完成！按得分排序：")
    print()
    
    sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)
    
    print("推荐 TOP 5 短线股票：")
    print()
    
    for i, stock in enumerate(sorted_results[:5], 1):
        print("  #" + str(i), stock['code'], "-", stock['name'])
        print("     综合得分:", str(stock['score']) + "/100")
        if stock['current_price']:
            print("     当前价格: $" + str(round(stock['current_price'], 2)))
        print("     推荐理由:")
        for reason in stock['reasons']:
            print("       -", reason)
        
        if stock['valuation']:
            print("     关键指标:")
            print("       PE:", str(round(stock['valuation']['pe_ratio'], 2)))
            print("       ROE:", str(round(stock['profitability']['roe'] * 100, 1)) + "%")
            print("       毛利率:", str(round(stock['profitability']['gross_margin'] * 100, 1)) + "%")
        print()
    
    print("=" * 70)
    print()
    print("风险提示：")
    print("   1. 本分析仅供参考，不构成投资建议")
    print("   2. 股市有风险，投资需谨慎")
    print("   3. 短线交易风险较高，请做好风险管理")
    print("   4. 建议设置止损止盈点位")
    print()


if __name__ == "__main__":
    asyncio.run(main())
