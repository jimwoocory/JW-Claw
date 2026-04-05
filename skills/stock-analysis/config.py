"""
股票分析系统配置文件
支持多种数据源配置
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Optional, List


@dataclass
class DataSourceConfig:
    """数据源配置"""
    
    name: str = "tushare"
    enabled: bool = True
    api_key: Optional[str] = None
    timeout: int = 30
    cache_enabled: bool = True
    cache_ttl: int = 3600


@dataclass
class StockAnalysisConfig:
    """股票分析系统主配置"""
    
    data_sources: Dict[str, DataSourceConfig] = field(default_factory=dict)
    default_data_source: str = "tushare"
    use_mock_data: bool = True
    risk_free_rate: float = 0.03
    market_return: float = 0.08
    default_discount_rate: float = 0.10
    default_forecast_period: int = 5
    default_terminal_growth: float = 0.03
    watchlist: List[str] = field(default_factory=list)
    industries: List[str] = field(default_factory=lambda: ["消费", "新能源", "金融", "有色", "科技", "医疗", "公用事业"])


def load_config(config_path: Optional[str] = None) -> StockAnalysisConfig:
    """加载配置文件"""
    
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
    
    config = StockAnalysisConfig()
    
    config.data_sources = {
        "tushare": DataSourceConfig(
            name="tushare",
            enabled=True,
            api_key=os.environ.get("TUSHARE_TOKEN"),
            timeout=30,
            cache_enabled=True,
            cache_ttl=3600
        ),
        "akshare": DataSourceConfig(
            name="akshare",
            enabled=True,
            timeout=30,
            cache_enabled=True,
            cache_ttl=3600
        ),
        "yfinance": DataSourceConfig(
            name="yfinance",
            enabled=False,
            timeout=30,
            cache_enabled=True,
            cache_ttl=3600
        ),
        "mock": DataSourceConfig(
            name="mock",
            enabled=True,
            timeout=10,
            cache_enabled=False,
            cache_ttl=0
        )
    }
    
    config.watchlist = [
        "600519", "000858", "002594", "300750",
        "601318", "600036", "601899", "000001",
        "601888", "600900"
    ]
    
    return config


def save_config(config: StockAnalysisConfig, config_path: Optional[str] = None):
    """保存配置文件"""
    
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
    
    import json
    
    config_dict = {
        "use_mock_data": config.use_mock_data,
        "risk_free_rate": config.risk_free_rate,
        "market_return": config.market_return,
        "default_discount_rate": config.default_discount_rate,
        "default_forecast_period": config.default_forecast_period,
        "default_terminal_growth": config.default_terminal_growth,
        "watchlist": config.watchlist,
        "industries": config.industries,
        "data_sources": {
            name: {
                "name": ds.name,
                "enabled": ds.enabled,
                "api_key": ds.api_key,
                "timeout": ds.timeout,
                "cache_enabled": ds.cache_enabled,
                "cache_ttl": ds.cache_ttl
            }
            for name, ds in config.data_sources.items()
        }
    }
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config_dict, f, indent=2, ensure_ascii=False)


def create_default_config():
    """创建默认配置文件"""
    
    config = load_config()
    save_config(config)
    
    example_env = os.path.join(os.path.dirname(__file__), ".env.example")
    with open(example_env, "w", encoding="utf-8") as f:
        f.write("# 股票分析系统环境变量配置\n")
        f.write("# 复制此文件为 .env 并填入真实的 API Key\n\n")
        f.write("# Tushare Token (可选，获取地址: https://tushare.pro/register)\n")
        f.write("TUSHARE_TOKEN=your_tushare_token_here\n\n")
        f.write("# AkShare (无需 API Key)\n")
        f.write("# YFinance (无需 API Key，主要用于美股)\n")
    
    return config


__all__ = [
    "DataSourceConfig",
    "StockAnalysisConfig",
    "load_config",
    "save_config",
    "create_default_config"
]
