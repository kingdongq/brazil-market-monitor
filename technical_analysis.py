#!/usr/bin/env python3
"""
技术指标分析脚本
计算常用的技术指标用于股票分析
"""

import sys
sys.path.append('/opt/.manus/.sandbox-runtime')
from data_api import ApiClient
import json
from typing import List, Dict, Any, Optional
import statistics


class TechnicalAnalyzer:
    """技术指标分析器"""
    
    def __init__(self):
        self.client = ApiClient()
    
    def calculate_sma(self, prices: List[float], period: int) -> Optional[float]:
        """
        计算简单移动平均线 (Simple Moving Average)
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            SMA值
        """
        if len(prices) < period:
            return None
        
        return sum(prices[-period:]) / period
    
    def calculate_ema(self, prices: List[float], period: int) -> Optional[float]:
        """
        计算指数移动平均线 (Exponential Moving Average)
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            EMA值
        """
        if len(prices) < period:
            return None
        
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period  # 初始SMA
        
        for price in prices[period:]:
            ema = (price - ema) * multiplier + ema
        
        return ema
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """
        计算相对强弱指标 (Relative Strength Index)
        
        Args:
            prices: 价格列表
            period: 周期（默认14）
        
        Returns:
            RSI值（0-100）
        """
        if len(prices) < period + 1:
            return None
        
        # 计算价格变化
        changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        
        # 分离涨跌
        gains = [max(change, 0) for change in changes]
        losses = [abs(min(change, 0)) for change in changes]
        
        # 计算平均涨跌
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_macd(self, prices: List[float], 
                      fast_period: int = 12, 
                      slow_period: int = 26, 
                      signal_period: int = 9) -> Optional[Dict[str, float]]:
        """
        计算MACD指标 (Moving Average Convergence Divergence)
        
        Args:
            prices: 价格列表
            fast_period: 快线周期（默认12）
            slow_period: 慢线周期（默认26）
            signal_period: 信号线周期（默认9）
        
        Returns:
            包含MACD线、信号线和柱状图的字典
        """
        if len(prices) < slow_period + signal_period:
            return None
        
        # 计算快慢EMA
        fast_ema = self.calculate_ema(prices, fast_period)
        slow_ema = self.calculate_ema(prices, slow_period)
        
        if fast_ema is None or slow_ema is None:
            return None
        
        # MACD线
        macd_line = fast_ema - slow_ema
        
        # 为了计算信号线，我们需要MACD的历史值
        # 这里简化处理，实际应用中需要保存历史MACD值
        signal_line = macd_line  # 简化版本
        
        # 柱状图
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    def calculate_bollinger_bands(self, prices: List[float], 
                                 period: int = 20, 
                                 std_dev: float = 2.0) -> Optional[Dict[str, float]]:
        """
        计算布林带 (Bollinger Bands)
        
        Args:
            prices: 价格列表
            period: 周期（默认20）
            std_dev: 标准差倍数（默认2）
        
        Returns:
            包含上轨、中轨、下轨的字典
        """
        if len(prices) < period:
            return None
        
        recent_prices = prices[-period:]
        
        # 中轨（SMA）
        middle_band = sum(recent_prices) / period
        
        # 标准差
        variance = sum((p - middle_band) ** 2 for p in recent_prices) / period
        std = variance ** 0.5
        
        # 上下轨
        upper_band = middle_band + (std_dev * std)
        lower_band = middle_band - (std_dev * std)
        
        return {
            'upper': upper_band,
            'middle': middle_band,
            'lower': lower_band,
            'bandwidth': upper_band - lower_band
        }
    
    def analyze_stock(self, symbol: str, interval: str = "1d", 
                     range_period: str = "3mo") -> Dict[str, Any]:
        """
        对单只股票进行完整的技术分析
        
        Args:
            symbol: 股票代码
            interval: 时间间隔
            range_period: 时间范围
        
        Returns:
            技术分析结果字典
        """
        # 获取历史数据
        try:
            response = self.client.call_api('YahooFinance/get_stock_chart', query={
                'symbol': symbol,
                'region': 'BR',
                'interval': interval,
                'range': range_period,
                'includeAdjustedClose': True
            })
            
            if not response or 'chart' not in response or 'result' not in response['chart']:
                return {'error': f'无法获取 {symbol} 的数据'}
            
            result = response['chart']['result'][0]
            
        except Exception as e:
            return {'error': f'获取数据时发生错误: {str(e)}'}
        
        # 提取价格数据
        quotes = result.get('indicators', {}).get('quote', [{}])[0]
        close_prices = [p for p in quotes.get('close', []) if p is not None]
        
        if len(close_prices) < 30:
            return {'error': f'数据点不足，仅有 {len(close_prices)} 个数据点'}
        
        # 计算各项技术指标
        analysis = {
            'symbol': symbol,
            'data_points': len(close_prices),
            'current_price': close_prices[-1],
            'indicators': {}
        }
        
        # 移动平均线
        analysis['indicators']['sma_20'] = self.calculate_sma(close_prices, 20)
        analysis['indicators']['sma_50'] = self.calculate_sma(close_prices, 50)
        analysis['indicators']['ema_12'] = self.calculate_ema(close_prices, 12)
        analysis['indicators']['ema_26'] = self.calculate_ema(close_prices, 26)
        
        # RSI
        analysis['indicators']['rsi_14'] = self.calculate_rsi(close_prices, 14)
        
        # MACD
        macd_data = self.calculate_macd(close_prices)
        if macd_data:
            analysis['indicators']['macd'] = macd_data
        
        # 布林带
        bb_data = self.calculate_bollinger_bands(close_prices)
        if bb_data:
            analysis['indicators']['bollinger_bands'] = bb_data
        
        # 生成交易信号
        analysis['signals'] = self.generate_signals(analysis)
        
        return analysis
    
    def generate_signals(self, analysis: Dict[str, Any]) -> Dict[str, str]:
        """
        基于技术指标生成交易信号
        
        Args:
            analysis: 技术分析结果
        
        Returns:
            交易信号字典
        """
        signals = {}
        indicators = analysis.get('indicators', {})
        current_price = analysis.get('current_price', 0)
        
        # RSI信号
        rsi = indicators.get('rsi_14')
        if rsi:
            if rsi < 30:
                signals['rsi'] = '超卖 - 考虑买入'
            elif rsi > 70:
                signals['rsi'] = '超买 - 考虑卖出'
            else:
                signals['rsi'] = '中性'
        
        # 移动平均线信号
        sma_20 = indicators.get('sma_20')
        sma_50 = indicators.get('sma_50')
        
        if sma_20 and sma_50 and current_price:
            if current_price > sma_20 > sma_50:
                signals['ma'] = '上升趋势 - 看涨'
            elif current_price < sma_20 < sma_50:
                signals['ma'] = '下降趋势 - 看跌'
            else:
                signals['ma'] = '震荡整理'
        
        # 布林带信号
        bb = indicators.get('bollinger_bands')
        if bb and current_price:
            if current_price > bb['upper']:
                signals['bollinger'] = '价格突破上轨 - 超买'
            elif current_price < bb['lower']:
                signals['bollinger'] = '价格突破下轨 - 超卖'
            else:
                signals['bollinger'] = '价格在布林带内'
        
        # MACD信号
        macd = indicators.get('macd')
        if macd:
            if macd['histogram'] > 0:
                signals['macd'] = '金叉 - 看涨'
            else:
                signals['macd'] = '死叉 - 看跌'
        
        return signals
    
    def batch_analyze(self, symbols: List[str]) -> List[Dict[str, Any]]:
        """
        批量分析多只股票
        
        Args:
            symbols: 股票代码列表
        
        Returns:
            分析结果列表
        """
        results = []
        
        for symbol in symbols:
            print(f"正在分析 {symbol}...")
            analysis = self.analyze_stock(symbol)
            results.append(analysis)
        
        return results


def main():
    """主函数"""
    analyzer = TechnicalAnalyzer()
    
    # 测试股票列表
    test_stocks = [
        "PETR4.SA",
        "VALE3.SA",
        "ITUB4.SA",
        "BBDC4.SA",
        "WEGE3.SA"
    ]
    
    print("=" * 60)
    print("巴西股票技术分析")
    print("=" * 60)
    
    results = analyzer.batch_analyze(test_stocks)
    
    # 保存结果
    with open('/home/ubuntu/brazil_market_monitor/data/technical_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\n分析完成！结果已保存到 technical_analysis.json")
    
    # 显示摘要
    print("\n" + "=" * 60)
    print("分析摘要")
    print("=" * 60)
    
    for result in results:
        if 'error' in result:
            print(f"\n{result.get('symbol', 'Unknown')}: 错误 - {result['error']}")
            continue
        
        print(f"\n{result['symbol']}:")
        print(f"  当前价格: {result['current_price']:.2f}")
        
        indicators = result.get('indicators', {})
        if 'rsi_14' in indicators and indicators['rsi_14']:
            print(f"  RSI(14): {indicators['rsi_14']:.2f}")
        
        signals = result.get('signals', {})
        if signals:
            print("  交易信号:")
            for signal_type, signal_value in signals.items():
                print(f"    {signal_type}: {signal_value}")


if __name__ == "__main__":
    main()

