"""
真实数据源接入模块
支持 Tushare、AkShare、YFinance 等
"""

import asyncio
import json
import os
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
from config import load_config, StockAnalysisConfig


class BaseDataProvider:
    """数据源基类"""
    
    def __init__(self, config: StockAnalysisConfig):
        self.config = config
        self.cache = {}
        self.cache_timestamps = {}
    
    def is_cache_valid(self, key: str) -> bool:
        """检查缓存是否有效"""
        if key not in self.cache_timestamps:
            return False
        
        timestamp = self.cache_timestamps[key]
        if (datetime.now() - timestamp).total_seconds() > 3600:
            return False
        
        return True
    
    def get_cache(self, key: str) -> Optional[Any]:
        """获取缓存数据"""
        if self.is_cache_valid(key):
            return self.cache.get(key)
        return None
    
    def set_cache(self, key: str, data: Any):
        """设置缓存数据"""
        self.cache[key] = data
        self.cache_timestamps[key] = datetime.now()
    
    async def get_stock_quote(self, stock_code: str) -> Optional[Dict]:
        """获取股票行情"""
        raise NotImplementedError
    
    async def get_balance_sheet(self, stock_code: str) -> Optional[Dict]:
        """获取资产负债表"""
        raise NotImplementedError
    
    async def get_income_statement(self, stock_code: str) -> Optional[Dict]:
        """获取利润表"""
        raise NotImplementedError
    
    async def get_cash_flow(self, stock_code: str) -> Optional[Dict]:
        """获取现金流量表"""
        raise NotImplementedError


class MockDataProvider(BaseDataProvider):
    """模拟数据源 - 用于开发测试"""
    
    async def get_stock_quote(self, stock_code: str) -> Optional[Dict]:
        cache_key = f"quote_{stock_code}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached
        
        data = {
            "stock_code": stock_code,
            "current_price": 45.80,
            "change": 1.25,
            "change_percent": 2.81,
            "volume": 85600000,
            "market_cap": 350000000000,
            "high": 46.50,
            "low": 44.20,
            "open": 44.55,
            "previous_close": 44.55
        }
        
        self.set_cache(cache_key, data)
        return data
    
    async def get_balance_sheet(self, stock_code: str) -> Optional[Dict]:
        cache_key = f"balance_{stock_code}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached
        
        data = {
            "stock_code": stock_code,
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
        }
        
        self.set_cache(cache_key, data)
        return data
    
    async def get_income_statement(self, stock_code: str) -> Optional[Dict]:
        cache_key = f"income_{stock_code}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached
        
        data = {
            "stock_code": stock_code,
            "revenue": 280000000000,
            "cost_of_revenue": 155000000000,
            "gross_profit": 125000000000,
            "operating_expenses": 45000000000,
            "operating_income": 80000000000,
            "net_income": 68000000000,
            "eps": 4.50,
            "ebitda": 95000000000
        }
        
        self.set_cache(cache_key, data)
        return data
    
    async def get_cash_flow(self, stock_code: str) -> Optional[Dict]:
        cache_key = f"cashflow_{stock_code}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached
        
        data = {
            "stock_code": stock_code,
            "operating_cash_flow": 85000000000,
            "investing_cash_flow": -28000000000,
            "financing_cash_flow": -18000000000,
            "net_cash_flow": 39000000000,
            "capital_expenditures": 25000000000,
            "free_cash_flow": 60000000000
        }
        
        self.set_cache(cache_key, data)
        return data


class TushareDataProvider(BaseDataProvider):
    """Tushare 数据源"""
    
    def __init__(self, config: StockAnalysisConfig):
        super().__init__(config)
        self.ts_api = None
        self._init_tushare()
    
    def _init_tushare(self):
        """初始化 Tushare"""
        try:
            import tushare as ts
            ds_config = self.config.data_sources.get("tushare")
            if ds_config and ds_config.api_key:
                self.ts_api = ts.pro_api(ds_config.api_key)
                print("Tushare 初始化成功")
            else:
                print("未配置 Tushare Token，使用模拟数据")
        except ImportError:
            print("未安装 tushare 库，使用模拟数据")
        except Exception as e:
            print(f"Tushare 初始化失败: {e}，使用模拟数据")
    
    async def get_stock_quote(self, stock_code: str) -> Optional[Dict]:
        if not self.ts_api:
            return None
        
        try:
            import tushare as ts
            
            ts_code = self._convert_to_ts_code(stock_code)
            
            df = ts.pro_bar(ts_code=ts_code, adj='qfq', start_date=(datetime.now() - timedelta(days=30)).strftime('%Y%m%d'), end_date=datetime.now().strftime('%Y%m%d'))
            
            if df is not None and len(df) > 0:
                latest = df.iloc[0]
                return {
                    "stock_code": stock_code,
                    "current_price": float(latest['close']),
                    "change": float(latest['close'] - latest['pre_close']),
                    "change_percent": float((latest['close'] - latest['pre_close']) / latest['pre_close'] * 100),
                    "volume": int(latest['vol']),
                    "market_cap": float(latest['amount']) / 10000,
                    "high": float(latest['high']),
                    "low": float(latest['low']),
                    "open": float(latest['open']),
                    "previous_close": float(latest['pre_close'])
                }
        except Exception as e:
            print(f"Tushare 获取行情失败: {e}")
        
        return None
    
    def _convert_to_ts_code(self, stock_code: str) -> str:
        """转换为 Tushare 代码格式"""
        if stock_code.startswith('6'):
            return f"{stock_code}.SH"
        else:
            return f"{stock_code}.SZ"


class AkShareDataProvider(BaseDataProvider):
    """AkShare 数据源"""
    
    def __init__(self, config: StockAnalysisConfig):
        super().__init__(config)
        self._init_akshare()
    
    def _init_akshare(self):
        """初始化 AkShare"""
        try:
            import akshare as ak
            print("AkShare 初始化成功")
        except ImportError:
            print("未安装 akshare 库，使用模拟数据")
        except Exception as e:
            print(f"AkShare 初始化失败: {e}，使用模拟数据")
    
    async def get_stock_quote(self, stock_code: str) -> Optional[Dict]:
        try:
            import akshare as ak
            
            df = ak.stock_zh_a_spot_em()
            
            stock_data = df[df['代码'] == stock_code]
            if not stock_data.empty:
                data = stock_data.iloc[0]
                return {
                    "stock_code": stock_code,
                    "current_price": float(data['最新价']),
                    "change": float(data['涨跌幅']),
                    "change_percent": float(data['涨跌幅']),
                    "volume": int(data['成交量']),
                    "market_cap": float(data['成交额']),
                    "high": float(data['最高']),
                    "low": float(data['最低']),
                    "open": float(data['今开']),
                    "previous_close": float(data['昨收'])
                }
        except Exception as e:
            print(f"AkShare 获取行情失败: {e}")
        
        return None


class DataProviderManager:
    """数据源管理器"""
    
    def __init__(self, config: StockAnalysisConfig):
        self.config = config
        self.providers: Dict[str, BaseDataProvider] = {}
        self.mock_provider = MockDataProvider(config)
        self._init_providers()
    
    def _init_providers(self):
        """初始化所有数据源"""
        
        self.providers["mock"] = self.mock_provider
        
        if self.config.data_sources.get("tushare", {}).get("enabled", False):
            self.providers["tushare"] = TushareDataProvider(self.config)
        
        if self.config.data_sources.get("akshare", {}).get("enabled", False):
            self.providers["akshare"] = AkShareDataProvider(self.config)
    
    async def get_stock_quote(self, stock_code: str, provider_name: Optional[str] = None) -> Optional[Dict]:
        """获取股票行情"""
        
        if self.config.use_mock_data:
            return await self.mock_provider.get_stock_quote(stock_code)
        
        providers_to_try = [provider_name] if provider_name else list(self.providers.keys())
        
        for name in providers_to_try:
            if name == "mock":
                continue
            
            provider = self.providers.get(name)
            if provider:
                try:
                    data = await provider.get_stock_quote(stock_code)
                    if data:
                        return data
                except Exception as e:
                    print(f"数据源 {name} 获取失败: {e}")
        
        return await self.mock_provider.get_stock_quote(stock_code)


__all__ = [
    "BaseDataProvider",
    "MockDataProvider",
    "TushareDataProvider",
    "AkShareDataProvider",
    "DataProviderManager"
]
