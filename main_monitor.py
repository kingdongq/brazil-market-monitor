#!/usr/bin/env python3
"""
巴西金融市场监测主脚本
整合数据获取、分析、建议生成和通知功能
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Any

# 导入自定义模块
from fetch_stock_data import BrazilStockDataFetcher
from technical_analysis import TechnicalAnalyzer
from investment_advisor import InvestmentAdvisor
from mcp_notion_integration import NotionIntegration, AsanaIntegration, GmailIntegration


class BrazilMarketMonitor:
    """巴西市场监测器"""
    
    def __init__(self):
        self.data_dir = '/home/ubuntu/brazil_market_monitor/data'
        self.reports_dir = '/home/ubuntu/brazil_market_monitor/reports'
        
        # 初始化各个模块
        self.stock_fetcher = BrazilStockDataFetcher()
        self.technical_analyzer = TechnicalAnalyzer()
        self.investment_advisor = InvestmentAdvisor()
        
        # 初始化MCP集成
        self.notion = NotionIntegration()
        self.asana = AsanaIntegration()
        self.gmail = GmailIntegration()
        
        # 确保目录存在
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def fetch_market_data(self) -> Dict[str, Any]:
        """
        获取市场数据
        
        Returns:
            包含所有市场数据的字典
        """
        print("=" * 60)
        print("步骤 1: 获取市场数据")
        print("=" * 60)
        
        # 获取IBOVESPA指数
        print("\n获取IBOVESPA指数...")
        ibovespa_data = self.stock_fetcher.fetch_ibovespa_index()
        if ibovespa_data:
            ibovespa_metrics = self.stock_fetcher.extract_key_metrics(ibovespa_data)
            self.stock_fetcher.save_to_json(
                ibovespa_metrics, 
                f'{self.data_dir}/ibovespa_latest.json'
            )
        else:
            ibovespa_metrics = {}
        
        # 获取主要股票数据
        print("\n获取主要股票数据...")
        stocks_data = self.stock_fetcher.fetch_all_major_stocks()
        self.stock_fetcher.save_to_json(
            stocks_data, 
            f'{self.data_dir}/stocks_latest.json'
        )
        
        return {
            'ibovespa': ibovespa_metrics,
            'stocks': stocks_data,
            'timestamp': datetime.now().isoformat()
        }
    
    def perform_technical_analysis(self, stocks_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        执行技术分析
        
        Args:
            stocks_data: 股票数据列表
        
        Returns:
            技术分析结果列表
        """
        print("\n" + "=" * 60)
        print("步骤 2: 执行技术分析")
        print("=" * 60)
        
        # 选择前5只股票进行技术分析
        symbols = [stock['symbol'] for stock in stocks_data[:5]]
        
        results = self.technical_analyzer.batch_analyze(symbols)
        
        # 保存结果
        with open(f'{self.data_dir}/technical_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        return results
    
    def generate_investment_advice(self, 
                                  ibovespa_data: Dict[str, Any],
                                  stocks_data: List[Dict[str, Any]],
                                  technical_analysis: List[Dict[str, Any]]) -> Dict[str, str]:
        """
        生成投资建议
        
        Args:
            ibovespa_data: IBOVESPA数据
            stocks_data: 股票数据
            technical_analysis: 技术分析结果
        
        Returns:
            包含各类报告的字典
        """
        print("\n" + "=" * 60)
        print("步骤 3: 生成投资建议")
        print("=" * 60)
        
        reports = {}
        
        # 生成市场分析报告
        print("\n生成市场分析报告...")
        market_analysis = self.investment_advisor.generate_market_analysis(
            ibovespa_data,
            stocks_data,
            technical_analysis
        )
        
        filename = f'market_analysis_{datetime.now().strftime("%Y%m%d_%H%M")}.md'
        self.investment_advisor.save_report(market_analysis, filename)
        reports['market_analysis'] = market_analysis
        
        # 生成投资组合建议
        print("\n生成投资组合建议...")
        portfolio_advice = self.investment_advisor.generate_portfolio_advice(
            stocks_data,
            [],  # 暂时不传入个股建议
            risk_profile="中等"
        )
        
        filename = f'portfolio_advice_{datetime.now().strftime("%Y%m%d_%H%M")}.md'
        self.investment_advisor.save_report(portfolio_advice, filename)
        reports['portfolio_advice'] = portfolio_advice
        
        return reports
    
    def send_notifications(self, reports: Dict[str, str], recipient_email: str = None):
        """
        发送通知
        
        Args:
            reports: 报告字典
            recipient_email: 收件人邮箱（可选）
        """
        print("\n" + "=" * 60)
        print("步骤 4: 发送通知")
        print("=" * 60)
        
        # 保存到Notion
        print("\n保存报告到Notion...")
        if 'market_analysis' in reports:
            title = f"巴西市场分析 - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            result = self.notion.create_market_report_page(
                reports['market_analysis'],
                title
            )
            print(f"Notion保存结果: {result.get('success', False)}")
        
        # 发送邮件（如果提供了收件人）
        if recipient_email:
            print(f"\n发送邮件到 {recipient_email}...")
            
            email_content = f"""
巴西金融市场监测报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}

{reports.get('market_analysis', '暂无市场分析')}

---

{reports.get('portfolio_advice', '暂无投资组合建议')}

---
本报告由自动化系统生成，仅供参考，不构成投资建议。
"""
            
            result = self.gmail.send_market_report(
                to_emails=[recipient_email],
                subject=f"巴西市场监测报告 - {datetime.now().strftime('%Y-%m-%d')}",
                content=email_content
            )
            print(f"邮件发送结果: {result.get('success', False)}")
        else:
            print("\n未提供收件人邮箱，跳过邮件发送")
    
    def run_full_monitoring_cycle(self, recipient_email: str = None):
        """
        运行完整的监测周期
        
        Args:
            recipient_email: 收件人邮箱（可选）
        """
        print("\n" + "=" * 70)
        print("巴西金融市场监测系统")
        print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
        try:
            # 1. 获取市场数据
            market_data = self.fetch_market_data()
            
            # 2. 执行技术分析
            technical_analysis = self.perform_technical_analysis(market_data['stocks'])
            
            # 3. 生成投资建议
            reports = self.generate_investment_advice(
                market_data['ibovespa'],
                market_data['stocks'],
                technical_analysis
            )
            
            # 4. 发送通知
            self.send_notifications(reports, recipient_email)
            
            print("\n" + "=" * 70)
            print("监测周期完成！")
            print("=" * 70)
            
            return True
            
        except Exception as e:
            print(f"\n错误: 监测过程中发生异常 - {str(e)}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='巴西金融市场监测系统')
    parser.add_argument('--email', type=str, help='接收报告的邮箱地址')
    parser.add_argument('--quick', action='store_true', help='快速模式（跳过部分分析）')
    
    args = parser.parse_args()
    
    # 创建监测器实例
    monitor = BrazilMarketMonitor()
    
    # 运行监测周期
    success = monitor.run_full_monitoring_cycle(recipient_email=args.email)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

