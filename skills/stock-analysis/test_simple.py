"""
简单测试脚本
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_agents import (
    StockQuoteFetcher,
    BalanceSheetFetcher,
    IncomeStatementFetcher,
    DCFValuator,
    StockAnalysisOrchestrator
)

async def test():
    print('测试股票分析子代理系统')
    print('=' * 50)
    
    print('\n1. 测试 StockQuoteFetcher')
    quote = StockQuoteFetcher()
    result = await quote.execute(stock_code='AAPL')
    print(f'   成功: {result.success}')
    if result.success:
        print(f'   当前价格: ${result.data["current_price"]}')
    
    print('\n2. 测试 BalanceSheetFetcher')
    balance = BalanceSheetFetcher()
    result = await balance.execute(stock_code='AAPL')
    print(f'   成功: {result.success}')
    
    print('\n3. 测试 IncomeStatementFetcher')
    income = IncomeStatementFetcher()
    result = await income.execute(stock_code='AAPL')
    print(f'   成功: {result.success}')
    
    print('\n4. 测试 DCFValuator')
    dcf = DCFValuator()
    result = await dcf.execute(stock_code='AAPL')
    print(f'   成功: {result.success}')
    if result.success:
        print(f'   内在价值: ${result.data["intrinsic_value"]:.2f}')
    
    print('\n5. 测试 Orchestrator 可用代理:')
    orch = StockAnalysisOrchestrator()
    print(f'   {orch.list_agents()}')
    
    print('\n' + '=' * 50)
    print('测试完成!')

if __name__ == "__main__":
    asyncio.run(test())
