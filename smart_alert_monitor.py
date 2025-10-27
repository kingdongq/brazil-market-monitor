#!/usr/bin/env python3
"""
智能预警监控系统
只在检测到重大市场事件时发送通知
"""

import json
import os
from datetime import datetime
from openai import OpenAI
try:
    from telegram_notifier import TelegramNotifier
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

# 初始化OpenAI客户端
client = OpenAI()

# 预警阈值配置
ALERT_THRESHOLDS = {
    'market_change': 2.0,      # IBOVESPA涨跌超过2%
    'stock_change': 5.0,       # 个股涨跌超过5%
    'rsi_overbought': 75,      # RSI超买阈值
    'rsi_oversold': 25,        # RSI超卖阈值
    'near_52w_high': 1.0,      # 距离52周高点1%以内
    'near_52w_low': 1.0,       # 距离52周低点1%以内
}

def load_data():
    """加载最新数据"""
    data_dir = '/home/ubuntu/brazil_market_monitor/data'
    
    try:
        with open(f'{data_dir}/ibovespa_latest.json', 'r') as f:
            index_data = json.load(f)
        
        with open(f'{data_dir}/stocks_latest.json', 'r') as f:
            stocks_data = json.load(f)
            if isinstance(stocks_data, list):
                stocks_data = {stock['symbol']: stock for stock in stocks_data}
        
        with open(f'{data_dir}/technical_analysis.json', 'r') as f:
            technical_data = json.load(f)
            if isinstance(technical_data, list):
                technical_data = {item['symbol']: item for item in technical_data}
        
        return index_data, stocks_data, technical_data
        
    except Exception as e:
        print(f"❌ 数据加载失败: {e}")
        return None, None, None

def detect_alerts(index_data, stocks_data, technical_data):
    """检测重大预警信号"""
    alerts = []
    
    # 1. 市场大幅波动
    market_change = abs(index_data.get('change_percent', 0))
    if market_change > ALERT_THRESHOLDS['market_change']:
        direction = "大幅上涨" if index_data.get('change_percent', 0) > 0 else "大幅下跌"
        alerts.append({
            'type': 'MARKET',
            'level': 'HIGH',
            'priority': 1,
            'symbol': 'IBOVESPA',
            'message': f"IBOVESPA{direction}：{index_data.get('change_percent', 0):+.2f}%",
            'detail': f"当前点位：{index_data.get('current_price', 0):,.2f}",
            'action': "建议关注市场情绪变化，评估持仓风险"
        })
    
    # 2. 个股异常波动
    for symbol, data in stocks_data.items():
        change = abs(data.get('change_percent', 0))
        if change > ALERT_THRESHOLDS['stock_change']:
            direction = "暴涨" if data.get('change_percent', 0) > 0 else "暴跌"
            alerts.append({
                'type': 'STOCK',
                'level': 'MEDIUM',
                'priority': 2,
                'symbol': symbol,
                'message': f"{data.get('name', symbol)} {direction}：{data.get('change_percent', 0):+.2f}%",
                'detail': f"当前价格：R$ {data.get('current_price', 0):.2f}",
                'action': f"建议查看公司公告，了解波动原因"
            })
    
    # 3. 技术指标极端信号
    for symbol, tech in technical_data.items():
        rsi = tech.get('rsi_14', 50)
        
        # 严重超买
        if rsi > ALERT_THRESHOLDS['rsi_overbought']:
            stock_name = stocks_data.get(symbol, {}).get('name', symbol)
            alerts.append({
                'type': 'TECHNICAL',
                'level': 'MEDIUM',
                'priority': 3,
                'symbol': symbol,
                'message': f"{stock_name} 严重超买",
                'detail': f"RSI={rsi:.1f}，警惕回调风险",
                'action': "建议考虑减仓或设置止盈"
            })
        
        # 严重超卖
        if rsi < ALERT_THRESHOLDS['rsi_oversold']:
            stock_name = stocks_data.get(symbol, {}).get('name', symbol)
            alerts.append({
                'type': 'TECHNICAL',
                'level': 'MEDIUM',
                'priority': 3,
                'symbol': symbol,
                'message': f"{stock_name} 严重超卖",
                'detail': f"RSI={rsi:.1f}，可能出现反弹",
                'action': "建议关注买入机会，等待反转信号"
            })
    
    # 4. 接近52周高点/低点
    current = index_data.get('current_price', 0)
    high_52w = index_data.get('high_52w', 0)
    low_52w = index_data.get('low_52w', 0)
    
    if high_52w > 0:
        distance_to_high = abs((current / high_52w - 1) * 100)
        if distance_to_high < ALERT_THRESHOLDS['near_52w_high']:
            alerts.append({
                'type': 'MARKET',
                'level': 'HIGH',
                'priority': 1,
                'symbol': 'IBOVESPA',
                'message': f"IBOVESPA接近52周高点",
                'detail': f"距离高点仅{distance_to_high:.2f}%",
                'action': "警惕获利回吐压力，建议谨慎追高"
            })
    
    if low_52w > 0:
        distance_to_low = abs((current / low_52w - 1) * 100)
        if distance_to_low < ALERT_THRESHOLDS['near_52w_low']:
            alerts.append({
                'type': 'MARKET',
                'level': 'HIGH',
                'priority': 1,
                'symbol': 'IBOVESPA',
                'message': f"IBOVESPA接近52周低点",
                'detail': f"距离低点仅{distance_to_low:.2f}%",
                'action': "可能是买入机会，但需确认底部"
            })
    
    # 按优先级排序
    alerts.sort(key=lambda x: x['priority'])
    
    return alerts

def generate_alert_analysis(alerts, index_data, stocks_data):
    """使用AI生成预警分析"""
    
    if not alerts:
        return None
    
    # 构建提示词
    prompt = f"""作为巴西市场分析师，系统检测到以下重大预警信号，请生成简要分析。

## 预警信号

"""
    
    for i, alert in enumerate(alerts[:5], 1):  # 最多分析前5个预警
        prompt += f"{i}. [{alert['level']}] {alert['message']}\n"
        prompt += f"   详情: {alert['detail']}\n"
        prompt += f"   建议: {alert['action']}\n\n"
    
    prompt += f"""
## 市场背景

IBOVESPA: {index_data.get('current_price', 0):,.2f} ({index_data.get('change_percent', 0):+.2f}%)

## 输出要求

生成一份**简洁的**预警分析，包含：

1. **情况总结**（50字以内，说明发生了什么）
2. **影响分析**（100字以内，分析可能的影响）
3. **应对建议**（3条具体建议，每条一句话）

**格式要求**:
- 使用Markdown
- 总长度控制在300字以内
- 语气专业、冷静、客观
- 避免恐慌或过度乐观

**重要**: 这是紧急预警，需要简洁明了，直接给出可执行建议。
"""
    
    try:
        print("🤖 正在生成AI分析...")
        
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "你是一位经验丰富的巴西市场分析师，擅长在市场异常时提供冷静客观的分析。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.7
        )
        
        analysis = response.choices[0].message.content
        return analysis
        
    except Exception as e:
        print(f"⚠️  AI分析生成失败: {e}")
        return None

def send_alert_notification(alerts, analysis, index_data):
    """发送预警通知到Telegram"""
    
    if not TELEGRAM_AVAILABLE:
        print("⚠️  Telegram不可用")
        return False
    
    try:
        notifier = TelegramNotifier()
        if not notifier.enabled:
            return False
        
        # 构建消息
        today = datetime.now().strftime('%m月%d日 %H:%M')
        
        message = f"🚨 *市场预警* - {today}\n\n"
        
        # 高优先级预警
        high_alerts = [a for a in alerts if a['level'] == 'HIGH']
        if high_alerts:
            message += "*⚠️ 重要预警*\n"
            for alert in high_alerts[:3]:
                message += f"• {alert['message']}\n"
                message += f"  _{alert['detail']}_\n"
            message += "\n"
        
        # 中优先级预警
        medium_alerts = [a for a in alerts if a['level'] == 'MEDIUM']
        if medium_alerts and len(high_alerts) < 3:
            message += "*📊 技术信号*\n"
            for alert in medium_alerts[:2]:
                message += f"• {alert['message']}\n"
            message += "\n"
        
        # IBOVESPA状态
        ibov_change = index_data.get('change_percent', 0)
        emoji = "📈" if ibov_change > 0 else "📉"
        message += f"{emoji} IBOVESPA: {index_data.get('current_price', 0):,.0f} ({ibov_change:+.2f}%)\n\n"
        
        # AI分析摘要（如果有）
        if analysis:
            # 提取第一段作为摘要
            summary = analysis.split('\n\n')[0].replace('#', '').strip()
            if len(summary) > 200:
                summary = summary[:200] + "..."
            message += f"💡 _{summary}_\n\n"
        
        message += "📄 _详细分析已生成_\n"
        message += "_周五19:00发送完整周报_"
        
        # 发送消息
        notifier.send_message(message)
        
        print("✅ Telegram预警通知已发送")
        return True
        
    except Exception as e:
        print(f"❌ Telegram发送失败: {e}")
        return False

def save_alert_report(alerts, analysis):
    """保存预警报告"""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    reports_dir = '/home/ubuntu/brazil_market_monitor/reports/alerts'
    os.makedirs(reports_dir, exist_ok=True)
    
    report_path = f'{reports_dir}/alert_{timestamp}.md'
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# 市场预警报告\n\n")
        f.write(f"**时间**: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n\n")
        f.write("---\n\n")
        
        f.write("## 预警信号\n\n")
        for i, alert in enumerate(alerts, 1):
            f.write(f"### {i}. [{alert['level']}] {alert['message']}\n\n")
            f.write(f"- **详情**: {alert['detail']}\n")
            f.write(f"- **建议**: {alert['action']}\n")
            f.write(f"- **类型**: {alert['type']}\n")
            f.write(f"- **标的**: {alert['symbol']}\n\n")
        
        if analysis:
            f.write("---\n\n")
            f.write("## AI分析\n\n")
            f.write(analysis)
            f.write("\n\n")
        
        f.write("---\n\n")
        f.write("*本预警由巴西投资助手自动生成*\n")
    
    print(f"✅ 预警报告已保存: {report_path}")
    return report_path

def main():
    """主函数"""
    print("=" * 80)
    print("🚨 智能预警监控系统")
    print("=" * 80)
    print()
    
    # 加载数据
    print("📥 正在加载数据...")
    index_data, stocks_data, technical_data = load_data()
    
    if not index_data or not stocks_data:
        print("❌ 数据加载失败，退出")
        return None
    
    print(f"✅ 数据加载成功")
    print()
    
    # 检测预警
    print("🔍 正在检测预警信号...")
    alerts = detect_alerts(index_data, stocks_data, technical_data)
    
    if not alerts:
        print("✅ 未检测到重大预警，市场正常")
        print()
        print("=" * 80)
        print("✅ 监控完成，无需发送通知")
        print("=" * 80)
        return None
    
    # 发现预警
    print(f"⚠️  检测到 {len(alerts)} 个预警信号:")
    print()
    
    for alert in alerts:
        print(f"  [{alert['level']}] {alert['message']}")
        print(f"       {alert['detail']}")
        print()
    
    # 生成AI分析
    analysis = generate_alert_analysis(alerts, index_data, stocks_data)
    
    # 保存报告
    report_file = save_alert_report(alerts, analysis)
    
    # 发送通知
    if TELEGRAM_AVAILABLE:
        print("📤 正在发送Telegram预警通知...")
        send_alert_notification(alerts, analysis, index_data)
    
    print()
    print("=" * 80)
    print("🚨 预警通知已发送！")
    print("=" * 80)
    print()
    print(f"预警报告: {report_file}")
    print(f"预警数量: {len(alerts)}")
    print(f"最高级别: {alerts[0]['level']}")
    print()
    
    return report_file

if __name__ == "__main__":
    main()

