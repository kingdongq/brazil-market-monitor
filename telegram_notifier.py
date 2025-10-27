#!/usr/bin/env python3
"""
Telegram通知模块
用于发送投资分析报告到Telegram
"""

import os
import json
import requests
from datetime import datetime
from pathlib import Path

class TelegramNotifier:
    """Telegram通知器"""
    
    def __init__(self):
        """初始化Telegram Bot"""
        # 从环境变量读取配置（需要用户提供）
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID', '')
        
        if not self.bot_token or not self.chat_id:
            print("⚠️  警告: Telegram配置未完成")
            print("请设置环境变量:")
            print("  export TELEGRAM_BOT_TOKEN='your_bot_token'")
            print("  export TELEGRAM_CHAT_ID='your_chat_id'")
            self.enabled = False
        else:
            self.enabled = True
            self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def send_message(self, text, parse_mode='Markdown'):
        """
        发送文本消息
        
        Args:
            text: 消息内容
            parse_mode: 解析模式 ('Markdown' 或 'HTML')
        
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            print("❌ Telegram未配置，跳过发送")
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': parse_mode,
                'disable_web_page_preview': True
            }
            
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                print("✅ Telegram消息发送成功")
                return True
            else:
                print(f"❌ Telegram消息发送失败: {response.status_code}")
                print(f"   错误信息: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram发送异常: {e}")
            return False
    
    def send_document(self, file_path, caption=''):
        """
        发送文件（如PDF报告）
        
        Args:
            file_path: 文件路径
            caption: 文件说明
        
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            print("❌ Telegram未配置，跳过发送")
            return False
        
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return False
        
        try:
            url = f"{self.base_url}/sendDocument"
            
            with open(file_path, 'rb') as file:
                files = {'document': file}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption,
                    'parse_mode': 'Markdown'
                }
                
                response = requests.post(url, data=data, files=files, timeout=30)
            
            if response.status_code == 200:
                print(f"✅ Telegram文件发送成功: {os.path.basename(file_path)}")
                return True
            else:
                print(f"❌ Telegram文件发送失败: {response.status_code}")
                print(f"   错误信息: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram文件发送异常: {e}")
            return False
    
    def send_daily_report(self, report_path, summary_data):
        """
        发送每日收盘分析报告
        
        Args:
            report_path: 报告PDF文件路径
            summary_data: 市场摘要数据（dict）
        
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            return False
        
        # 构建消息文本
        today = datetime.now().strftime('%Y年%m月%d日')
        
        # 提取关键信息
        ibov_price = summary_data.get('ibovespa_price', 'N/A')
        ibov_change = summary_data.get('ibovespa_change', 0)
        
        # 获取推荐股票
        recommendations = summary_data.get('recommendations', [])
        buy_list = [r for r in recommendations if r.get('action') == 'BUY']
        hold_list = [r for r in recommendations if r.get('action') == 'HOLD']
        watch_list = [r for r in recommendations if r.get('action') == 'WATCH']
        
        # 构建消息
        message = f"""📊 *巴西市场收盘分析* - {today}

*市场概况*
IBOVESPA: {ibov_price:,.2f} 点 ({ibov_change:+.2f}%)

*今日重点*
"""
        
        if buy_list:
            message += "\n✅ *买入建议*\n"
            for stock in buy_list[:3]:  # 最多显示3只
                message += f"  • {stock.get('name', 'N/A')} ({stock.get('symbol', 'N/A')})\n"
        
        if hold_list:
            message += "\n📌 *持有建议*\n"
            for stock in hold_list[:3]:
                message += f"  • {stock.get('name', 'N/A')} ({stock.get('symbol', 'N/A')})\n"
        
        if watch_list:
            message += "\n⚠️ *观望建议*\n"
            for stock in watch_list[:3]:
                message += f"  • {stock.get('name', 'N/A')} ({stock.get('symbol', 'N/A')})\n"
        
        message += f"\n📄 完整报告已发送（PDF附件）\n"
        message += f"\n---\n_由巴西投资助手自动生成_"
        
        # 先发送文本消息
        self.send_message(message)
        
        # 再发送PDF文件
        caption = f"📊 完整分析报告 - {today}"
        return self.send_document(report_path, caption)
    
    def send_weekly_summary(self, report_path, summary_data):
        """
        发送每周市场总结
        
        Args:
            report_path: 周报PDF文件路径
            summary_data: 周度摘要数据（dict）
        
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            return False
        
        # 构建消息文本
        week_num = datetime.now().isocalendar()[1]
        
        # 提取关键信息
        ibov_weekly_change = summary_data.get('ibovespa_weekly_change', 0)
        top_gainers = summary_data.get('top_gainers', [])
        top_losers = summary_data.get('top_losers', [])
        next_week_focus = summary_data.get('next_week_focus', [])
        
        # 构建消息
        message = f"""📈 *巴西市场周报* - 第{week_num}周

*本周表现*
IBOVESPA: {ibov_weekly_change:+.2f}%

*涨幅榜*
"""
        
        for i, stock in enumerate(top_gainers[:3], 1):
            message += f"{i}. {stock.get('name', 'N/A')}: {stock.get('change', 0):+.2f}%\n"
        
        if top_losers:
            message += "\n*跌幅榜*\n"
            for i, stock in enumerate(top_losers[:3], 1):
                message += f"{i}. {stock.get('name', 'N/A')}: {stock.get('change', 0):+.2f}%\n"
        
        if next_week_focus:
            message += "\n*下周关注*\n"
            for item in next_week_focus[:3]:
                message += f"• {item}\n"
        
        message += f"\n📄 完整周报已发送（PDF附件）\n"
        message += f"\n---\n_由巴西投资助手自动生成_"
        
        # 先发送文本消息
        self.send_message(message)
        
        # 再发送PDF文件
        caption = f"📈 每周市场总结 - 第{week_num}周"
        return self.send_document(report_path, caption)
    
    def send_alert(self, alert_type, message):
        """
        发送重要提醒
        
        Args:
            alert_type: 提醒类型 ('INFO', 'WARNING', 'CRITICAL')
            message: 提醒内容
        
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            return False
        
        # 根据类型选择图标
        icons = {
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'CRITICAL': '🚨'
        }
        icon = icons.get(alert_type, 'ℹ️')
        
        text = f"{icon} *{alert_type}*\n\n{message}"
        return self.send_message(text)
    
    def test_connection(self):
        """
        测试Telegram连接
        
        Returns:
            bool: 连接是否正常
        """
        if not self.enabled:
            print("❌ Telegram未配置")
            return False
        
        try:
            url = f"{self.base_url}/getMe"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                bot_name = data.get('result', {}).get('first_name', 'Unknown')
                print(f"✅ Telegram连接成功！Bot名称: {bot_name}")
                
                # 发送测试消息
                test_msg = """🎉 *配置成功！*

您的巴西投资助手已连接到Telegram。

从现在开始，您将在以下时间收到通知：
• 每日18:30 - 收盘分析报告
• 每周五19:00 - 每周市场总结

祝投资顺利！ 📈"""
                
                self.send_message(test_msg)
                return True
            else:
                print(f"❌ Telegram连接失败: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram连接异常: {e}")
            return False


def main():
    """测试Telegram通知功能"""
    print("=" * 80)
    print("Telegram通知器测试")
    print("=" * 80)
    
    # 创建通知器
    notifier = TelegramNotifier()
    
    if not notifier.enabled:
        print("\n请先配置Telegram:")
        print("1. 创建Bot（联系 @BotFather）")
        print("2. 获取Chat ID（联系 @userinfobot）")
        print("3. 设置环境变量:")
        print("   export TELEGRAM_BOT_TOKEN='your_token'")
        print("   export TELEGRAM_CHAT_ID='your_chat_id'")
        return
    
    # 测试连接
    print("\n测试1: 连接测试")
    notifier.test_connection()
    
    # 测试发送消息
    print("\n测试2: 发送文本消息")
    notifier.send_message("这是一条测试消息 📊")
    
    # 测试发送提醒
    print("\n测试3: 发送提醒")
    notifier.send_alert('INFO', '这是一条信息提醒')
    notifier.send_alert('WARNING', '这是一条警告提醒')
    
    print("\n" + "=" * 80)
    print("✅ 测试完成！请检查您的Telegram是否收到消息。")
    print("=" * 80)


if __name__ == '__main__':
    main()

