#!/usr/bin/env python3
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_agents import StockQuoteFetcher, CoreOperatingDataFetcher, DCFValuator


async def analyze_stock(stock_code, stock_name):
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
            reasons.append("Price up " + str(price_change) + "%")
        elif price_change > -2:
            score += 10
            reasons.append("Minor pullback")
    
    if operating_result.success:
        valuation = operating_result.data['valuation']
        profitability = operating_result.data['profitability']
        financial_health = operating_result.data['financial_health']
        
        if valuation['pe_ratio'] < 30:
            score += 20
            reasons.append("PE " + str(round(valuation['pe_ratio'], 2)) + " reasonable")
        
        if profitability['roe'] > 0.15:
            score += 25
            reasons.append("ROE " + str(round(profitability['roe'] * 100, 1)) + "% strong")
        
        if profitability['gross_margin'] > 0.3:
            score += 15
            reasons.append("Gross margin " + str(round(profitability['gross_margin'] * 100, 1)) + "%")
        
        if financial_health['current_ratio'] > 1.5:
            score += 10
            reasons.append("Current ratio " + str(financial_health['current_ratio']) + " healthy")
    
    if dcf_result.success:
        intrinsic_value = dcf_result.data['intrinsic_value']
        current_price = quote_result.data['current_price'] if quote_result.success else 100
        
        if intrinsic_value > current_price * 1.1:
            score += 15
            reasons.append("DCF $" + str(round(intrinsic_value, 2)) + " upside")
    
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
    print("----------------------------------------------------------------------")
    print("Short-Term Stock Recommendation")
    print("----------------------------------------------------------------------")
    print()
    
    stocks_to_analyze = [
        ("AAPL", "Apple Inc."),
        ("MSFT", "Microsoft Corp."),
        ("GOOGL", "Alphabet Inc."),
        ("AMZN", "Amazon.com Inc."),
        ("NVDA", "NVIDIA Corp."),
        ("TSLA", "Tesla Inc."),
        ("META", "Meta Platforms"),
        ("JPM", "JPMorgan Chase")
    ]
    
    print("Analyzing", len(stocks_to_analyze), "stocks...")
    print()
    
    results = []
    for code, name in stocks_to_analyze:
        print("  Analyzing", code, "-", name, "...", end=" ", flush=True)
        result = await analyze_stock(code, name)
        results.append(result)
        print("Score:", result['score'])
    
    print()
    print("----------------------------------------------------------------------")
    print("Analysis Complete! Sorted by score:")
    print()
    
    sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)
    
    print("TOP 5 Recommendations:")
    print()
    
    for i, stock in enumerate(sorted_results[:5], 1):
        print("  #" + str(i), stock['code'], "-", stock['name'])
        print("     Score:", str(stock['score']) + "/100")
        if stock['current_price']:
            print("     Price: $" + str(round(stock['current_price'], 2)))
        print("     Reasons:")
        for reason in stock['reasons']:
            print("       -", reason)
        
        if stock['valuation']:
            print("     Key Metrics:")
            print("       PE:", str(round(stock['valuation']['pe_ratio'], 2)))
            print("       ROE:", str(round(stock['profitability']['roe'] * 100, 1)) + "%")
            print("       Gross Margin:", str(round(stock['profitability']['gross_margin'] * 100, 1)) + "%")
        print()
    
    print("----------------------------------------------------------------------")
    print()
    print("DISCLAIMER:")
    print("   1. For educational purposes only")
    print("   2. Not investment advice")
    print("   3. Invest at your own risk")
    print()


if __name__ == "__main__":
    asyncio.run(main())
