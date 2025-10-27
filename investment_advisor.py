#!/usr/bin/env python3
"""
投资建议生成脚本
使用OpenAI API结合技术分析和市场数据生成投资建议
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from openai import OpenAI


class InvestmentAdvisor:
    """投资建议生成器"""
    
    def __init__(self, model: str = "gemini-2.5-flash"):
        """
        初始化投资建议生成器
        
        Args:
            model: 使用的模型名称
        """
        self.client = OpenAI()  # API密钥已在环境变量中配置
        self.model = model
    
    def generate_market_analysis(self, 
                                ibovespa_data: Dict[str, Any],
                                stocks_data: List[Dict[str, Any]],
                                technical_analysis: List[Dict[str, Any]]) -> str:
        """
        生成市场分析报告
        
        Args:
            ibovespa_data: IBOVESPA指数数据
            stocks_data: 股票数据列表
            technical_analysis: 技术分析结果列表
        
        Returns:
            市场分析报告文本
        """
        # 构建prompt
        prompt = f"""你是一位专业的巴西金融市场分析师。请基于以下数据生成一份详细的市场分析报告。

# 市场概况

IBOVESPA指数:
- 当前点位: {ibovespa_data.get('current_price', 'N/A')}
- 涨跌幅: {ibovespa_data.get('price_change_percent', 0):.2f}%
- 52周高点: {ibovespa_data.get('52_week_high', 'N/A')}
- 52周低点: {ibovespa_data.get('52_week_low', 'N/A')}

# 主要股票表现

"""
        
        # 添加股票数据
        for stock in stocks_data[:10]:  # 只取前10只
            prompt += f"""
{stock.get('symbol', 'N/A')} ({stock.get('company_name', 'N/A')}):
- 当前价格: {stock.get('current_price', 0):.2f} {stock.get('currency', 'BRL')}
- 涨跌幅: {stock.get('price_change_percent', 0):.2f}%
- 行业: {stock.get('sector', 'N/A')}
- 市盈率: {stock.get('pe_ratio', 'N/A')}
"""
        
        # 添加技术分析
        prompt += "\n# 技术分析结果\n"
        for analysis in technical_analysis:
            if 'error' not in analysis:
                prompt += f"""
{analysis.get('symbol', 'N/A')}:
- 当前价格: {analysis.get('current_price', 0):.2f}
- RSI(14): {analysis.get('indicators', {}).get('rsi_14', 'N/A')}
- 交易信号: {json.dumps(analysis.get('signals', {}), ensure_ascii=False)}
"""
        
        prompt += """

请提供:
1. 当前巴西股市的整体趋势分析
2. 主要行业板块的表现评估
3. 值得关注的个股及原因
4. 市场风险提示
5. 短期（1周）和中期（1个月）的市场展望

请用专业但易懂的语言撰写，适合投资者阅读。使用中文回复。
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位经验丰富的巴西金融市场分析师，擅长技术分析和基本面分析。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"生成市场分析时发生错误: {str(e)}"
    
    def generate_stock_recommendation(self, 
                                     stock_data: Dict[str, Any],
                                     technical_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        为单只股票生成投资建议
        
        Args:
            stock_data: 股票基本数据
            technical_analysis: 技术分析结果
        
        Returns:
            投资建议字典
        """
        symbol = stock_data.get('symbol', 'Unknown')
        
        # 构建prompt
        prompt = f"""请为以下股票提供投资建议：

股票代码: {symbol}
公司名称: {stock_data.get('company_name', 'N/A')}
行业: {stock_data.get('sector', 'N/A')}

# 当前市场数据
- 当前价格: {stock_data.get('current_price', 0):.2f} {stock_data.get('currency', 'BRL')}
- 涨跌幅: {stock_data.get('price_change_percent', 0):.2f}%
- 市盈率: {stock_data.get('pe_ratio', 'N/A')}
- 市值: {stock_data.get('market_cap', 'N/A')}
- 52周高点: {stock_data.get('52_week_high', 0):.2f}
- 52周低点: {stock_data.get('52_week_low', 0):.2f}

# 技术分析
"""
        
        if 'error' not in technical_analysis:
            indicators = technical_analysis.get('indicators', {})
            signals = technical_analysis.get('signals', {})
            
            prompt += f"""
- RSI(14): {indicators.get('rsi_14', 'N/A')}
- SMA(20): {indicators.get('sma_20', 'N/A')}
- SMA(50): {indicators.get('sma_50', 'N/A')}

交易信号:
{json.dumps(signals, ensure_ascii=False, indent=2)}
"""
        
        prompt += """

请提供:
1. 投资评级（强烈买入/买入/持有/卖出/强烈卖出）
2. 目标价位区间
3. 投资理由（3-5点）
4. 风险提示
5. 建议的持仓比例（占投资组合的百分比）

请用简洁专业的语言回复，使用中文。
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位专业的股票分析师，擅长结合技术面和基本面提供投资建议。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            recommendation = {
                'symbol': symbol,
                'company_name': stock_data.get('company_name', 'N/A'),
                'current_price': stock_data.get('current_price', 0),
                'analysis_date': datetime.now().isoformat(),
                'recommendation_text': response.choices[0].message.content
            }
            
            return recommendation
            
        except Exception as e:
            return {
                'symbol': symbol,
                'error': f"生成投资建议时发生错误: {str(e)}"
            }
    
    def generate_portfolio_advice(self, 
                                 stocks_data: List[Dict[str, Any]],
                                 recommendations: List[Dict[str, Any]],
                                 risk_profile: str = "中等") -> str:
        """
        生成投资组合建议
        
        Args:
            stocks_data: 股票数据列表
            recommendations: 个股建议列表
            risk_profile: 风险偏好（保守/中等/激进）
        
        Returns:
            投资组合建议文本
        """
        prompt = f"""作为投资组合管理顾问，请基于以下信息为风险偏好为"{risk_profile}"的投资者构建一个巴西股票投资组合。

# 可选股票池

"""
        
        for stock in stocks_data[:15]:
            prompt += f"""
{stock.get('symbol', 'N/A')} - {stock.get('company_name', 'N/A')}
- 行业: {stock.get('sector', 'N/A')}
- 当前价格: {stock.get('current_price', 0):.2f}
- 涨跌幅: {stock.get('price_change_percent', 0):.2f}%
"""
        
        prompt += f"""

# 个股分析建议

已有 {len(recommendations)} 只股票的详细分析。

请提供:
1. 推荐的投资组合配置（选择5-8只股票）
2. 每只股票的建议配置比例
3. 行业分散化策略
4. 投资组合的预期风险和收益特征
5. 定期再平衡建议

风险偏好说明:
- 保守: 偏好大盘蓝筹股，稳定收益
- 中等: 平衡成长和稳定
- 激进: 追求高成长，可承受较高波动

请用中文回复，提供清晰的配置建议。
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位资深的投资组合管理专家，擅长资产配置和风险管理。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=3000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"生成投资组合建议时发生错误: {str(e)}"
    
    def save_report(self, content: str, filename: str):
        """
        保存报告到文件
        
        Args:
            content: 报告内容
            filename: 文件名
        """
        filepath = f'/home/ubuntu/brazil_market_monitor/reports/{filename}'
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"报告已保存到 {filepath}")


def main():
    """主函数"""
    advisor = InvestmentAdvisor()
    
    # 加载数据
    print("=" * 60)
    print("加载市场数据...")
    print("=" * 60)
    
    try:
        with open('/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json', 'r') as f:
            ibovespa_data = json.load(f)
        
        with open('/home/ubuntu/brazil_market_monitor/data/stocks_latest.json', 'r') as f:
            stocks_data = json.load(f)
        
        with open('/home/ubuntu/brazil_market_monitor/data/technical_analysis.json', 'r') as f:
            technical_analysis = json.load(f)
        
        print(f"✓ 已加载 IBOVESPA 数据")
        print(f"✓ 已加载 {len(stocks_data)} 只股票数据")
        print(f"✓ 已加载 {len(technical_analysis)} 只股票的技术分析")
        
    except FileNotFoundError as e:
        print(f"错误: 找不到数据文件 - {e}")
        return
    
    # 生成市场分析报告
    print("\n" + "=" * 60)
    print("生成市场分析报告...")
    print("=" * 60)
    
    market_analysis = advisor.generate_market_analysis(
        ibovespa_data, 
        stocks_data, 
        technical_analysis
    )
    
    print(market_analysis)
    advisor.save_report(market_analysis, f'market_analysis_{datetime.now().strftime("%Y%m%d")}.md')
    
    # 为前3只股票生成详细建议
    print("\n" + "=" * 60)
    print("生成个股投资建议...")
    print("=" * 60)
    
    recommendations = []
    for i, stock in enumerate(stocks_data[:3]):
        print(f"\n正在分析 {stock.get('symbol', 'Unknown')}...")
        
        # 找到对应的技术分析
        tech_analysis = next(
            (ta for ta in technical_analysis if ta.get('symbol') == stock.get('symbol')),
            {'error': '无技术分析数据'}
        )
        
        recommendation = advisor.generate_stock_recommendation(stock, tech_analysis)
        recommendations.append(recommendation)
        
        if 'error' not in recommendation:
            print(recommendation['recommendation_text'])
    
    # 保存个股建议
    with open('/home/ubuntu/brazil_market_monitor/reports/stock_recommendations.json', 'w', encoding='utf-8') as f:
        json.dump(recommendations, f, ensure_ascii=False, indent=2)
    
    # 生成投资组合建议
    print("\n" + "=" * 60)
    print("生成投资组合建议...")
    print("=" * 60)
    
    portfolio_advice = advisor.generate_portfolio_advice(
        stocks_data,
        recommendations,
        risk_profile="中等"
    )
    
    print(portfolio_advice)
    advisor.save_report(portfolio_advice, f'portfolio_advice_{datetime.now().strftime("%Y%m%d")}.md')
    
    print("\n" + "=" * 60)
    print("所有报告生成完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()

