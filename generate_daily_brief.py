#!/usr/bin/env python3
"""
每日市场快报生成器（精简版）
只关注核心指标和重大预警，避免信息冗余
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

# 核心关注股票（精选5只）
CORE_STOCKS = [
    'WEGE3.SA',   # WEG - 工业龙头
    'ITUB4.SA',   # Itaú - 银行业代表
    'PETR4.SA',   # Petrobras - 能源板块
    'VALE3.SA',   # Vale - 大宗商品
    'RENT3.SA',   # Localiza - 消费/服务业
]

def load_data():
    """加载最新数据"""
    data_dir = '/home/ubuntu/brazil_market_monitor/data'
    
    try:
        # IBOVESPA指数
        with open(f'{data_dir}/ibovespa_latest.json', 'r') as f:
            index_data = json.load(f)
        
        # 股票数据
        with open(f'{data_dir}/stocks_latest.json', 'r') as f:
            all_stocks = json.load(f)
        
        # 处理列表格式
        if isinstance(all_stocks, list):
            all_stocks = {stock['symbol']: stock for stock in all_stocks}
        
        # 只提取核心股票
        core_stocks = {k: v for k, v in all_stocks.items() if k in CORE_STOCKS}
        
        # 技术分析
        with open(f'{data_dir}/technical_analysis.json', 'r') as f:
            technical_data = json.load(f)
        
        # 处理列表格式
        if isinstance(technical_data, list):
            technical_data = {item['symbol']: item for item in technical_data}
        
        return index_data, core_stocks, technical_data
        
    except Exception as e:
        print(f"❌ 数据加载失败: {e}")
        return None, None, None

def detect_alerts(index_data, stocks_data, technical_data):
    """检测重大预警信号"""
    alerts = []
    
    # 1. 市场大幅波动
    if abs(index_data.get('change_percent', 0)) > 2:
        alerts.append({
            'type': 'MARKET',
            'level': 'HIGH',
            'message': f"IBOVESPA大幅波动：{index_data.get('change_percent', 0):+.2f}%"
        })
    
    # 2. 个股异常波动
    for symbol, data in stocks_data.items():
        change = data.get('change_percent', 0)
        if abs(change) > 5:
            alerts.append({
                'type': 'STOCK',
                'level': 'MEDIUM',
                'symbol': symbol,
                'message': f"{data.get('name', symbol)} 异常波动：{change:+.2f}%"
            })
    
    # 3. 技术指标极端信号
    for symbol, tech in technical_data.items():
        if symbol not in CORE_STOCKS:
            continue
            
        rsi = tech.get('rsi_14', 50)
        
        # 超买
        if rsi > 75:
            alerts.append({
                'type': 'TECHNICAL',
                'level': 'MEDIUM',
                'symbol': symbol,
                'message': f"{symbol} 严重超买（RSI={rsi:.1f}），警惕回调"
            })
        
        # 超卖
        if rsi < 25:
            alerts.append({
                'type': 'TECHNICAL',
                'level': 'MEDIUM',
                'symbol': symbol,
                'message': f"{symbol} 严重超卖（RSI={rsi:.1f}），可能反弹"
            })
    
    # 4. 接近52周高点/低点
    current = index_data.get('current_price', 0)
    high_52w = index_data.get('high_52w', 0)
    low_52w = index_data.get('low_52w', 0)
    
    if high_52w > 0:
        distance_to_high = (current / high_52w - 1) * 100
        if abs(distance_to_high) < 1:
            alerts.append({
                'type': 'MARKET',
                'level': 'HIGH',
                'message': f"IBOVESPA接近52周高点（距离{distance_to_high:+.2f}%），警惕获利回吐"
            })
    
    return alerts

def generate_brief_report(index_data, stocks_data, technical_data, alerts):
    """生成精简快报"""
    
    today = datetime.now().strftime('%Y年%m月%d日')
    
    # 构建提示词
    prompt = f"""作为巴西市场分析师，生成今日市场快报（精简版）。

**重要**: 这是每日快报，不是完整分析报告。保持简洁，只报告关键信息。

## 数据

### IBOVESPA指数
- 当前: {index_data.get('current_price', 0):,.2f} 点
- 涨跌: {index_data.get('change_percent', 0):+.2f}%
- 52周高点: {index_data.get('high_52w', 0):,.2f}
- 52周低点: {index_data.get('low_52w', 0):,.2f}

### 核心5只股票
"""
    
    for symbol, data in stocks_data.items():
        tech = technical_data.get(symbol, {})
        prompt += f"""
{data.get('name', symbol)} ({symbol}):
- 价格: R$ {data.get('current_price', 0):.2f}
- 涨跌: {data.get('change_percent', 0):+.2f}%
- RSI: {tech.get('rsi_14', 'N/A')}
- 信号: {tech.get('signal', 'N/A')}
"""
    
    if alerts:
        prompt += "\n### 检测到的预警\n"
        for alert in alerts:
            prompt += f"- [{alert['level']}] {alert['message']}\n"
    
    prompt += """

## 输出要求

生成一份**简洁的**每日市场快报，包含：

1. **市场一句话总结**（20字以内）
2. **今日关注**（3-5个要点，每个一句话）
3. **核心股票速览**（5只股票，每只一句话评价）
4. **明日策略**（一句话建议）
5. **预警提示**（如有，否则省略）

**格式要求**:
- 使用Markdown
- 总长度控制在500字以内
- 不要长篇大论
- 不要重复每周报告的内容
- 只报告今日关键变化

**语气**: 专业、简洁、直接
"""
    
    try:
        print("🤖 正在生成每日快报...")
        
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "你是一位经验丰富的巴西市场分析师，擅长用简洁的语言传达关键信息。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.7
        )
        
        report = response.choices[0].message.content
        return report
        
    except Exception as e:
        print(f"❌ AI生成失败: {e}")
        return None

def save_report(report):
    """保存报告"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    reports_dir = '/home/ubuntu/brazil_market_monitor/reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    report_path = f'{reports_dir}/daily_brief_{timestamp}.md'
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# 巴西市场每日快报\n\n")
        f.write(f"**日期**: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n\n")
        f.write("---\n\n")
        f.write(report)
        f.write("\n\n---\n\n")
        f.write("*本快报由巴西投资助手自动生成*\n")
        f.write("*每周五19:00会发送完整的周度分析报告*\n")
    
    print(f"✅ 快报已保存: {report_path}")
    return report_path

def send_telegram_brief(report, alerts, index_data, stocks_data):
    """发送Telegram简报"""
    if not TELEGRAM_AVAILABLE:
        return False
    
    try:
        notifier = TelegramNotifier()
        if not notifier.enabled:
            return False
        
        # 构建消息
        today = datetime.now().strftime('%m月%d日')
        
        message = f"📊 *巴西市场快报* - {today}\n\n"
        
        # IBOVESPA
        ibov_change = index_data.get('change_percent', 0)
        emoji = "📈" if ibov_change > 0 else "📉" if ibov_change < 0 else "➡️"
        message += f"{emoji} IBOVESPA: {index_data.get('current_price', 0):,.0f} ({ibov_change:+.2f}%)\n\n"
        
        # 核心股票（只显示涨跌幅）
        message += "*核心5股*\n"
        for symbol, data in sorted(stocks_data.items(), key=lambda x: x[1].get('change_percent', 0), reverse=True):
            change = data.get('change_percent', 0)
            emoji = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
            name = data.get('name', symbol).split()[0]  # 只取第一个词
            message += f"{emoji} {name}: {change:+.1f}%\n"
        
        # 预警（如有）
        if alerts:
            high_alerts = [a for a in alerts if a['level'] == 'HIGH']
            if high_alerts:
                message += f"\n⚠️ *重要预警*\n"
                for alert in high_alerts[:2]:  # 最多2条
                    message += f"• {alert['message']}\n"
        
        message += "\n📄 _完整快报已生成_\n"
        message += "_每周五19:00发送详细周报_"
        
        # 发送消息
        notifier.send_message(message)
        
        return True
        
    except Exception as e:
        print(f"⚠️  Telegram发送失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 80)
    print("📊 巴西市场每日快报生成器（精简版）")
    print("=" * 80)
    print()
    
    # 加载数据
    print("📥 正在加载数据...")
    index_data, stocks_data, technical_data = load_data()
    
    if not index_data or not stocks_data:
        print("❌ 数据加载失败，退出")
        return None
    
    print(f"✅ 已加载IBOVESPA指数和{len(stocks_data)}只核心股票")
    print()
    
    # 检测预警
    print("🔍 正在检测预警信号...")
    alerts = detect_alerts(index_data, stocks_data, technical_data)
    
    if alerts:
        print(f"⚠️  检测到{len(alerts)}个预警信号:")
        for alert in alerts:
            print(f"   [{alert['level']}] {alert['message']}")
    else:
        print("✅ 未检测到重大预警")
    print()
    
    # 生成快报
    report = generate_brief_report(index_data, stocks_data, technical_data, alerts)
    
    if report:
        # 保存快报
        report_file = save_report(report)
        
        # 发送Telegram
        if TELEGRAM_AVAILABLE:
            print("📤 正在发送Telegram通知...")
            send_telegram_brief(report, alerts, index_data, stocks_data)
        
        print()
        print("=" * 80)
        print("✅ 每日快报生成完成！")
        print("=" * 80)
        print()
        print(f"快报位置: {report_file}")
        print()
        print("快报预览：")
        print("-" * 80)
        print(report[:300])
        print("...")
        print()
        
        return report_file
    else:
        print("❌ 快报生成失败")
        return None

if __name__ == "__main__":
    main()

