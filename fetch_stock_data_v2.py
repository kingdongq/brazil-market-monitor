#!/usr/bin/env python3
"""
巴西股票市场数据获取脚本 V2
改进版：正确处理时区和交易日判断
"""

import sys
sys.path.append('/opt/.manus/.sandbox-runtime')
from data_api import ApiClient
import json
from datetime import datetime, timedelta
import pytz


class BrazilMarketDataFetcher:
    """巴西市场数据获取器"""
    
    def __init__(self):
        self.client = ApiClient()
        self.brazil_tz = pytz.timezone('America/Sao_Paulo')
        
        # 主要股票列表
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
            "RDOR3.SA",  # Rede D'Or
            "ELET3.SA",  # Eletrobras
            "GGBR4.SA",  # Gerdau
        ]
    
    def get_brazil_time(self):
        """获取当前巴西时间"""
        return datetime.now(self.brazil_tz)
    
    def is_trading_day(self, dt=None):
        """判断是否为交易日（周一至周五）"""
        if dt is None:
            dt = self.get_brazil_time()
        return dt.weekday() < 5  # 0-4 是周一到周五
    
    def is_trading_hours(self, dt=None):
        """判断是否在交易时间内（10:00-17:00 巴西时间）"""
        if dt is None:
            dt = self.get_brazil_time()
        
        if not self.is_trading_day(dt):
            return False
        
        hour = dt.hour
        return 10 <= hour < 17
    
    def get_market_status(self):
        """获取市场状态"""
        now = self.get_brazil_time()
        
        if not self.is_trading_day(now):
            return {
                'status': 'closed',
                'reason': 'weekend' if now.weekday() >= 5 else 'holiday',
                'message': '市场休市（周末）' if now.weekday() >= 5 else '市场休市（假日）',
                'next_open': self.get_next_trading_day(now)
            }
        
        if self.is_trading_hours(now):
            return {
                'status': 'open',
                'message': '市场开盘中',
                'close_time': now.replace(hour=17, minute=0, second=0)
            }
        elif now.hour < 10:
            return {
                'status': 'pre_market',
                'message': '盘前时段',
                'open_time': now.replace(hour=10, minute=0, second=0)
            }
        else:
            return {
                'status': 'after_hours',
                'message': '盘后时段',
                'close_time': now.replace(hour=17, minute=0, second=0)
            }
    
    def get_next_trading_day(self, dt):
        """获取下一个交易日"""
        next_day = dt + timedelta(days=1)
        while not self.is_trading_day(next_day):
            next_day += timedelta(days=1)
        return next_day.replace(hour=10, minute=0, second=0)
    
    def fetch_ibovespa(self):
        """获取IBOVESPA指数数据"""
        print("正在获取IBOVESPA指数数据...")
        
        try:
            response = self.client.call_api('YahooFinance/get_stock_chart', query={
                'symbol': '^BVSP',
                'region': 'BR',
                'interval': '1d',
                'range': '5d',
                'includeAdjustedClose': True
            })
            
            if response and 'chart' in response and 'result' in response['chart']:
                result = response['chart']['result'][0]
                meta = result['meta']
                
                # 获取数据时间戳
                data_timestamp = meta.get('regularMarketTime', 0)
                data_time = datetime.fromtimestamp(data_timestamp, tz=self.brazil_tz)
                
                ibovespa_data = {
                    'symbol': '^BVSP',
                    'name': 'IBOVESPA',
                    'current_price': meta.get('regularMarketPrice', 0),
                    'previous_close': meta.get('previousClose', 0),
                    'open': meta.get('regularMarketOpen', 0),
                    'day_high': meta.get('regularMarketDayHigh', 0),
                    'day_low': meta.get('regularMarketDayLow', 0),
                    'volume': meta.get('regularMarketVolume', 0),
                    '52_week_high': meta.get('fiftyTwoWeekHigh', 0),
                    '52_week_low': meta.get('fiftyTwoWeekLow', 0),
                    'currency': meta.get('currency', 'BRL'),
                    'exchange': meta.get('exchangeName', 'SAO'),
                    'data_timestamp': data_timestamp,
                    'data_time': data_time.strftime('%Y-%m-%d %H:%M:%S %Z'),
                    'fetch_time': self.get_brazil_time().strftime('%Y-%m-%d %H:%M:%S %Z'),
                }
                
                # 计算涨跌
                if ibovespa_data['previous_close'] > 0:
                    change = ibovespa_data['current_price'] - ibovespa_data['previous_close']
                    change_pct = (change / ibovespa_data['previous_close']) * 100
                    ibovespa_data['price_change'] = round(change, 2)
                    ibovespa_data['price_change_percent'] = round(change_pct, 2)
                
                print(f"✓ IBOVESPA: {ibovespa_data['current_price']:,.2f}")
                print(f"  数据时间: {ibovespa_data['data_time']}")
                
                return ibovespa_data
            else:
                print("✗ 无法获取IBOVESPA数据")
                return None
                
        except Exception as e:
            print(f"✗ 获取IBOVESPA数据时出错: {str(e)}")
            return None
    
    def fetch_stock(self, symbol):
        """获取单只股票数据"""
        try:
            response = self.client.call_api('YahooFinance/get_stock_chart', query={
                'symbol': symbol,
                'region': 'BR',
                'interval': '1d',
                'range': '5d',
                'includeAdjustedClose': True
            })
            
            if response and 'chart' in response and 'result' in response['chart']:
                result = response['chart']['result'][0]
                meta = result['meta']
                
                # 获取数据时间戳
                data_timestamp = meta.get('regularMarketTime', 0)
                data_time = datetime.fromtimestamp(data_timestamp, tz=self.brazil_tz)
                
                stock_data = {
                    'symbol': symbol,
                    'company_name': meta.get('longName', symbol),
                    'current_price': meta.get('regularMarketPrice', 0),
                    'previous_close': meta.get('previousClose', 0),
                    'open': meta.get('regularMarketOpen', 0),
                    'day_high': meta.get('regularMarketDayHigh', 0),
                    'day_low': meta.get('regularMarketDayLow', 0),
                    'volume': meta.get('regularMarketVolume', 0),
                    '52_week_high': meta.get('fiftyTwoWeekHigh', 0),
                    '52_week_low': meta.get('fiftyTwoWeekLow', 0),
                    'market_cap': meta.get('marketCap', 0),
                    'currency': meta.get('currency', 'BRL'),
                    'exchange': meta.get('exchangeName', 'SAO'),
                    'sector': meta.get('sector', 'N/A'),
                    'industry': meta.get('industry', 'N/A'),
                    'data_timestamp': data_timestamp,
                    'data_time': data_time.strftime('%Y-%m-%d %H:%M:%S %Z'),
                    'fetch_time': self.get_brazil_time().strftime('%Y-%m-%d %H:%M:%S %Z'),
                }
                
                # 计算涨跌
                if stock_data['previous_close'] > 0:
                    change = stock_data['current_price'] - stock_data['previous_close']
                    change_pct = (change / stock_data['previous_close']) * 100
                    stock_data['price_change'] = round(change, 2)
                    stock_data['price_change_percent'] = round(change_pct, 2)
                else:
                    stock_data['price_change'] = 0
                    stock_data['price_change_percent'] = 0
                
                return stock_data
            else:
                return {'symbol': symbol, 'error': 'No data available'}
                
        except Exception as e:
            return {'symbol': symbol, 'error': str(e)}
    
    def fetch_all_stocks(self):
        """获取所有股票数据"""
        print(f"\n正在获取 {len(self.major_stocks)} 只股票数据...")
        
        stocks_data = []
        success_count = 0
        
        for symbol in self.major_stocks:
            stock_data = self.fetch_stock(symbol)
            stocks_data.append(stock_data)
            
            if 'error' not in stock_data:
                success_count += 1
                price = stock_data['current_price']
                change_pct = stock_data.get('price_change_percent', 0)
                print(f"✓ {symbol}: R$ {price:.2f} ({change_pct:+.2f}%)")
            else:
                print(f"✗ {symbol}: {stock_data['error']}")
        
        print(f"\n成功获取 {success_count}/{len(self.major_stocks)} 只股票数据")
        
        return stocks_data
    
    def save_data(self, ibovespa_data, stocks_data):
        """保存数据到文件"""
        import os
        
        # 确保目录存在
        os.makedirs('/home/ubuntu/brazil_market_monitor/data', exist_ok=True)
        
        # 保存IBOVESPA数据
        if ibovespa_data:
            with open('/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json', 'w', encoding='utf-8') as f:
                json.dump(ibovespa_data, f, indent=2, ensure_ascii=False)
            print("✓ IBOVESPA数据已保存")
        
        # 保存股票数据
        if stocks_data:
            with open('/home/ubuntu/brazil_market_monitor/data/stocks_latest.json', 'w', encoding='utf-8') as f:
                json.dump(stocks_data, f, indent=2, ensure_ascii=False)
            print("✓ 股票数据已保存")
    
    def run(self):
        """运行数据获取"""
        print("=" * 60)
        print("巴西股票市场数据获取 V2")
        print("=" * 60)
        
        # 显示当前时间
        now = self.get_brazil_time()
        print(f"\n当前巴西时间: {now.strftime('%Y年%m月%d日 %H:%M:%S %Z')}")
        print(f"星期: {['周一', '周二', '周三', '周四', '周五', '周六', '周日'][now.weekday()]}")
        
        # 显示市场状态
        market_status = self.get_market_status()
        print(f"\n市场状态: {market_status['message']}")
        
        if market_status['status'] == 'closed':
            print(f"下次开盘: {market_status['next_open'].strftime('%Y年%m月%d日 %H:%M')}")
            print("\n⚠️  注意: 市场休市，显示的是上一个交易日的收盘数据")
        elif market_status['status'] == 'open':
            print("✅ 市场开盘中，数据为实时数据（延迟15-20分钟）")
        elif market_status['status'] == 'pre_market':
            print(f"开盘时间: {market_status['open_time'].strftime('%H:%M')}")
            print("\n⚠️  注意: 盘前时段，显示的是上一个交易日的收盘数据")
        else:
            print("⚠️  注意: 盘后时段，显示的是今日收盘数据")
        
        print("\n" + "-" * 60)
        
        # 获取数据
        ibovespa_data = self.fetch_ibovespa()
        stocks_data = self.fetch_all_stocks()
        
        # 保存数据
        print("\n" + "-" * 60)
        self.save_data(ibovespa_data, stocks_data)
        
        print("\n" + "=" * 60)
        print("数据获取完成")
        print("=" * 60)


def main():
    fetcher = BrazilMarketDataFetcher()
    fetcher.run()


if __name__ == "__main__":
    main()

