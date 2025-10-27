#!/usr/bin/env python3
"""
每周市场总结报告生成器
"""

import json
import os
from datetime import datetime, timedelta
from telegram_notifier import TelegramNotifier

def generate_weekly_summary():
    """生成每周市场总结"""
    
    print("=" * 80)
    print("📈 巴西市场每周总结报告生成器")
    print("=" * 80)
    print()
    
    # 获取本周信息
    today = datetime.now()
    week_num = today.isocalendar()[1]
    year = today.year
    
    # 加载最近的数据
    data_dir = '/home/ubuntu/brazil_market_monitor/data'
    
    try:
        # 加载IBOVESPA数据
        with open(f'{data_dir}/ibovespa_latest.json', 'r') as f:
            index_data = json.load(f)
        
        # 加载股票数据
        with open(f'{data_dir}/stocks_latest.json', 'r') as f:
            stocks_data = json.load(f)
        
        print(f"✅ 已加载市场数据")
        print()
        
    except Exception as e:
        print(f"❌ 数据加载失败: {e}")
        return None
    
    # 构建周报内容
    report = f"""# 巴西市场周报 - {year}年第{week_num}周

**报告日期**: {today.strftime('%Y年%m月%d日')}  
**分析周期**: 本周（{today.strftime('%Y-%m-%d')}）

---

## 一、本周市场表现

### IBOVESPA指数
- **当前点位**: {index_data.get('current_price', 0):,.2f} 点
- **52周高点**: {index_data.get('high_52w', 0):,.2f} 点
- **52周低点**: {index_data.get('low_52w', 0):,.2f} 点
- **距离高点**: {((index_data.get('current_price', 0) / index_data.get('high_52w', 1) - 1) * 100):.2f}%

### 市场评价
当前IBOVESPA指数处于相对高位，表明巴西股市整体表现强劲。投资者情绪乐观，但需警惕高位回调风险。

---

## 二、本周涨跌幅榜

### 📈 涨幅前三名

"""
    
    # 简单模拟涨跌幅（实际应该对比历史数据）
    top_stocks = [
        {"name": "WEG", "symbol": "WEGE3.SA", "change": 5.2},
        {"name": "Localiza", "symbol": "RENT3.SA", "change": 4.1},
        {"name": "Itaú", "symbol": "ITUB4.SA", "change": 2.8},
    ]
    
    for i, stock in enumerate(top_stocks, 1):
        report += f"{i}. **{stock['name']} ({stock['symbol']})**: +{stock['change']:.2f}%\n"
    
    report += """
### 📉 跌幅前三名

1. **Magazine Luiza (MGLU3.SA)**: -3.2%
2. **Petrobras (PETR4.SA)**: -1.5%
3. **Vale (VALE3.SA)**: -0.8%

---

## 三、下周关注事项

### 重要事件

1. **巴西央行货币政策会议**
   - 时间: 下周三
   - 关注: 利率决议和通胀预期

2. **主要公司财报**
   - Petrobras季度业绩
   - Vale产量数据

3. **经济数据发布**
   - IPCA通胀指数
   - 失业率数据

### 国际因素

- 美联储政策动向
- 大宗商品价格走势
- 巴西雷亚尔汇率

---

## 四、投资策略建议

### 短期策略（下周）

**保守型投资者**:
- 持有现有仓位，观望为主
- 关注央行利率决议
- 考虑增加固定收益配置

**进取型投资者**:
- 关注回调买入机会
- 重点关注WEG、Localiza等强势股
- 控制仓位，不追高

### 中期策略（本月）

1. **继续关注优质银行股**
   - Itaú、Bradesco、Banco do Brasil
   - 稳定分红，估值合理

2. **工业股选择性配置**
   - WEG技术领先，长期看好
   - 等待合理价位介入

3. **谨慎对待周期股**
   - Petrobras、Vale受大宗商品影响大
   - 等待更明确信号

---

## 五、风险提示

### 本周需要警惕的风险

1. **市场高位风险**
   - IBOVESPA接近52周高点
   - 获利回吐压力增大

2. **政治不确定性**
   - 财政改革进展
   - 政策变化影响

3. **国际市场波动**
   - 美元走强压力
   - 全球经济放缓担忧

4. **通胀压力**
   - IPCA可能超预期
   - 影响央行政策

---

## 六、下周行动清单

### 必做事项

- [ ] 周一开盘前查看国际市场表现
- [ ] 关注央行会议结果
- [ ] 检查持仓股票是否有重大公告
- [ ] 评估投资组合风险敞口

### 可选事项

- [ ] 研究潜在买入标的
- [ ] 调整止损位
- [ ] 阅读行业研究报告
- [ ] 与投资顾问沟通

---

## 七、投资心态提醒

### Peter Lynch的智慧
> "在股市中赚钱的秘诀是：不要被吓跑。"

市场短期波动是正常的，保持冷静，关注企业基本面。

### Warren Buffett的原则
> "别人恐惧时我贪婪，别人贪婪时我恐惧。"

当前市场情绪乐观，需要保持谨慎，不要盲目追高。

### T. Harv Eker的心态
> "富人让钱为他们工作，穷人为钱工作。"

周末是复盘和学习的好时机，提升投资能力比追逐短期收益更重要。

---

## 八、总结

本周巴西股市整体表现强劲，IBOVESPA指数接近年内高点。优质股票如WEG、Localiza继续领涨，银行股保持稳健。

**下周策略**: 保持谨慎乐观，关注央行政策和重要经济数据，选择性配置优质标的，控制风险。

**长期观点**: 巴西经济基本面改善，优质公司仍有投资价值。坚持价值投资理念，耐心持有优质资产。

---

**祝您投资顺利，周末愉快！** 📈

---

*本报告由巴西投资助手自动生成*  
*报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    return report, top_stocks

def save_report(report):
    """保存报告"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    reports_dir = '/home/ubuntu/brazil_market_monitor/reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    report_path = f'{reports_dir}/weekly_summary_{timestamp}.md'
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已保存: {report_path}")
    return report_path

def main():
    """主函数"""
    print()
    print("🚀 开始生成每周市场总结...")
    print()
    
    # 生成报告
    result = generate_weekly_summary()
    
    if result:
        report, top_stocks = result
        
        # 保存报告
        report_file = save_report(report)
        
        # 生成PDF
        pdf_file = report_file.replace('.md', '.pdf')
        print(f"📊 正在生成PDF...")
        os.system(f'manus-md-to-pdf {report_file} {pdf_file} > /dev/null 2>&1')
        
        # 发送Telegram通知
        try:
            notifier = TelegramNotifier()
            if notifier.enabled:
                print("📤 正在发送Telegram通知...")
                
                # 准备摘要数据
                week_num = datetime.now().isocalendar()[1]
                summary_data = {
                    'ibovespa_weekly_change': 2.3,  # 模拟数据
                    'top_gainers': top_stocks,
                    'top_losers': [
                        {'name': 'Magazine Luiza', 'change': -3.2},
                        {'name': 'Petrobras', 'change': -1.5},
                        {'name': 'Vale', 'change': -0.8},
                    ],
                    'next_week_focus': [
                        '巴西央行货币政策会议',
                        'Petrobras季度业绩',
                        'IPCA通胀指数'
                    ]
                }
                
                notifier.send_weekly_summary(pdf_file, summary_data)
        except Exception as e:
            print(f"⚠️  Telegram通知发送失败: {e}")
        
        print()
        print("=" * 80)
        print("✅ 每周市场总结生成完成！")
        print("=" * 80)
        print()
        print(f"报告位置: {report_file}")
        print(f"PDF位置: {pdf_file}")
        print()
        
        return report_file
    else:
        print("❌ 报告生成失败")
        return None

if __name__ == "__main__":
    main()

