#!/usr/bin/env python3
"""
巴西股票数据获取脚本
从Yahoo Finance API获取B3交易所的股票数据
"""

import sys
sys.path.append('/opt/.manus/.sandbox-runtime')
from data_api import ApiClient
import json
from datetime import datetime
from typing import Dict, List, Any, Optional


class BrazilStockDataFetcher:
    """巴西股票数据获取器"""
    
    def __init__(self):
        self.client = ApiClient()
        self.region = "BR"
        self.lang = "pt-BR"
        
        # 巴西主要股票列表（IBOVESPA成分股）
        self.major_stocks = [
            "PETR4.SA",  # Petrobras
            "VALE3.SA",  # Vale
            "ITUB4.SA",  # Itaú Unibanco
            "BBDC4.SA",  # Bradesco
            "BBAS3.SA",  # Banco do Brasil
            "ABEV3.SA",  # Ambev
            "WEGE3.SA",  # WEG
            "RENT3.SA",  # Localiza
            "B3SA3.SA",  # B3
            "MGLU3.SA",  # Magazine Luiza
            "SUZB3.SA",  # Suzano
            "JBSS3.SA",  # JBS
            "RDOR3.SA",  # Rede D'Or
            "ELET3.SA",  # Eletrobras
            "GGBR4.SA",  # Gerdau
        ]
    
    def fetch_stock_chart(self, symbol: str, interval: str = "1d", 
                         range_period: str = "5d") -> Optional[Dict[str, Any]]:
        """
        获取股票图表数据
        
        Args:
            symbol: 股票代码（如 PETR4.SA）
            interval: 时间间隔（1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo）
            range_period: 时间范围（1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max）
        
        Returns:
            股票图表数据字典
        """
        try:
            response = self.client.call_api('YahooFinance/get_stock_chart', query={
                'symbol': symbol,
                'region': self.region,
                'interval': interval,
                'range': range_period,
                'includeAdjustedClose': True,
                'events': 'div,split'
            })
            
            if response and 'chart' in response and 'result' in response['chart']:
                return response['chart']['result'][0]
            else:
                print(f"警告: 无法获取 {symbol} 的数据")
                return None
                
        except Exception as e:
            print(f"错误: 获取 {symbol} 数据时发生异常: {str(e)}")
            return None
    
    def fetch_stock_profile(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        获取股票公司详细信息
        
        Args:
            symbol: 股票代码
        
        Returns:
            公司详细信息字典
        """
        try:
            response = self.client.call_api('YahooFinance/get_stock_profile', query={
                'symbol': symbol,
                'region': self.region,
                'lang': self.lang
            })
            
            return response
            
        except Exception as e:
            print(f"错误: 获取 {symbol} 公司信息时发生异常: {str(e)}")
            return None
    
    def fetch_stock_insights(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        获取股票分析洞察
        
        Args:
            symbol: 股票代码
        
        Returns:
            股票分析洞察字典
        """
        try:
            response = self.client.call_api('YahooFinance/get_stock_insights', query={
                'symbol': symbol
            })
            
            return response
            
        except Exception as e:
            print(f"错误: 获取 {symbol} 分析洞察时发生异常: {str(e)}")
            return None
    
    def extract_key_metrics(self, chart_data: Dict[str, Any], 
                           profile_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        从原始数据中提取关键指标
        
        Args:
            chart_data: 图表数据
            profile_data: 公司信息数据（可选）
        
        Returns:
            关键指标字典
        """
        metrics = {}
        
        # 提取基本信息
        meta = chart_data.get('meta', {})
        metrics['symbol'] = meta.get('symbol', 'N/A')
        metrics['currency'] = meta.get('currency', 'BRL')
        metrics['exchange'] = meta.get('exchangeName', 'N/A')
        metrics['timestamp'] = datetime.now().isoformat()
        
        # 提取价格信息
        metrics['current_price'] = meta.get('regularMarketPrice', 0)
        metrics['previous_close'] = meta.get('previousClose', 0)
        metrics['day_high'] = meta.get('regularMarketDayHigh', 0)
        metrics['day_low'] = meta.get('regularMarketDayLow', 0)
        metrics['volume'] = meta.get('regularMarketVolume', 0)
        
        # 计算价格变化
        if metrics['previous_close'] > 0:
            metrics['price_change'] = metrics['current_price'] - metrics['previous_close']
            metrics['price_change_percent'] = (metrics['price_change'] / metrics['previous_close']) * 100
        else:
            metrics['price_change'] = 0
            metrics['price_change_percent'] = 0
        
        # 提取52周高低
        metrics['52_week_high'] = meta.get('fiftyTwoWeekHigh', 0)
        metrics['52_week_low'] = meta.get('fiftyTwoWeekLow', 0)
        
        # 如果有公司信息，提取额外数据
        if profile_data:
            asset_profile = profile_data.get('assetProfile', {})
            summary_detail = profile_data.get('summaryDetail', {})
            
            metrics['company_name'] = profile_data.get('quoteType', {}).get('longName', 'N/A')
            metrics['sector'] = asset_profile.get('sector', 'N/A')
            metrics['industry'] = asset_profile.get('industry', 'N/A')
            
            # 提取估值指标
            pe_ratio = summary_detail.get('trailingPE', {})
            if isinstance(pe_ratio, dict):
                metrics['pe_ratio'] = pe_ratio.get('raw', 0)
            else:
                metrics['pe_ratio'] = pe_ratio if pe_ratio else 0
            
            market_cap = summary_detail.get('marketCap', {})
            if isinstance(market_cap, dict):
                metrics['market_cap'] = market_cap.get('raw', 0)
            else:
                metrics['market_cap'] = market_cap if market_cap else 0
        
        return metrics
    
    def fetch_ibovespa_index(self) -> Optional[Dict[str, Any]]:
        """
        获取IBOVESPA指数数据
        
        Returns:
            IBOVESPA指数数据字典
        """
        return self.fetch_stock_chart("^BVSP", interval="1d", range_period="5d")
    
    def fetch_all_major_stocks(self) -> List[Dict[str, Any]]:
        """
        获取所有主要股票的数据
        
        Returns:
            主要股票数据列表
        """
        all_data = []
        
        print(f"开始获取 {len(self.major_stocks)} 只主要股票的数据...")
        
        for symbol in self.major_stocks:
            print(f"正在获取 {symbol} 的数据...")
            
            # 获取图表数据
            chart_data = self.fetch_stock_chart(symbol)
            if not chart_data:
                continue
            
            # 获取公司信息
            profile_data = self.fetch_stock_profile(symbol)
            
            # 提取关键指标
            metrics = self.extract_key_metrics(chart_data, profile_data)
            
            all_data.append(metrics)
        
        print(f"成功获取 {len(all_data)} 只股票的数据")
        return all_data
    
    def save_to_json(self, data: Any, filename: str):
        """
        保存数据到JSON文件
        
        Args:
            data: 要保存的数据
            filename: 文件名
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"数据已保存到 {filename}")


def main():
    """主函数"""
    fetcher = BrazilStockDataFetcher()
    
    # 获取IBOVESPA指数
    print("=" * 60)
    print("获取IBOVESPA指数数据")
    print("=" * 60)
    ibovespa_data = fetcher.fetch_ibovespa_index()
    if ibovespa_data:
        ibovespa_metrics = fetcher.extract_key_metrics(ibovespa_data)
        print(f"IBOVESPA当前点位: {ibovespa_metrics['current_price']:.2f}")
        print(f"涨跌幅: {ibovespa_metrics['price_change_percent']:.2f}%")
        fetcher.save_to_json(ibovespa_metrics, '/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json')
    
    # 获取所有主要股票数据
    print("\n" + "=" * 60)
    print("获取主要股票数据")
    print("=" * 60)
    stocks_data = fetcher.fetch_all_major_stocks()
    
    # 保存数据
    fetcher.save_to_json(stocks_data, '/home/ubuntu/brazil_market_monitor/data/stocks_latest.json')
    
    # 显示摘要
    print("\n" + "=" * 60)
    print("数据获取摘要")
    print("=" * 60)
    print(f"总共获取: {len(stocks_data)} 只股票")
    
    # 显示涨幅前5名
    sorted_by_change = sorted(stocks_data, key=lambda x: x.get('price_change_percent', 0), reverse=True)
    print("\n涨幅前5名:")
    for i, stock in enumerate(sorted_by_change[:5], 1):
        print(f"{i}. {stock['symbol']}: {stock['price_change_percent']:.2f}%")
    
    # 显示跌幅前5名
    print("\n跌幅前5名:")
    for i, stock in enumerate(sorted_by_change[-5:], 1):
        print(f"{i}. {stock['symbol']}: {stock['price_change_percent']:.2f}%")


if __name__ == "__main__":
    main()

