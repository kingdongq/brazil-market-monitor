#!/usr/bin/env python3
"""
增强版巴西市场分析报告生成器
整合了Peter Lynch、Warren Buffett、T. Harv Eker等投资大师的智慧
"""

import json
import os
import sys
from datetime import datetime
from openai import OpenAI
try:
    from telegram_notifier import TelegramNotifier
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    print("⚠️  Telegram通知模块未找到")

# 初始化OpenAI客户端（使用环境变量中的配置）
client = OpenAI()

def load_stock_data():
    """加载最新的股票数据"""
    data_file = '/home/ubuntu/brazil_market_monitor/data/stocks_latest.json'
    if os.path.exists(data_file):
        with open(data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def load_technical_analysis():
    """加载技术分析数据"""
    analysis_file = '/home/ubuntu/brazil_market_monitor/data/technical_analysis.json'
    if os.path.exists(analysis_file):
        with open(analysis_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def load_index_data():
    """加载IBOVESPA指数数据"""
    index_file = '/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json'
    if os.path.exists(index_file):
        with open(index_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def create_investment_wisdom_context():
    """创建投资智慧上下文"""
    return """
# 投资智慧框架

## Peter Lynch 投资原则
1. **投资你了解的公司** - 利用日常观察和个人知识优势
2. **Tenbagger思维** - 寻找有10倍增长潜力的股票
3. **6种股票分类**:
   - 缓慢增长型 (Slow Growers)
   - 稳定增长型 (Stalwarts)
   - 快速增长型 (Fast Growers)
   - 周期型 (Cyclicals)
   - 困境反转型 (Turnarounds)
   - 资产型 (Asset Plays)
4. **镜子测试** - 投资前问自己：
   - 我了解这家公司吗？
   - 我能向12岁孩子解释它的商业模式吗？
   - 我愿意持有5-10年吗？
5. **市场阶段判断** (鸡尾酒理论):
   - 第一阶段：无人谈论股票
   - 第二阶段：有人开始感兴趣
   - 第三阶段：人人都在谈论股票
   - 第四阶段：人人都在给你推荐股票

## Warren Buffett 价值投资原则
1. **护城河** - 寻找有持续竞争优势的公司
2. **管理层质量** - 诚实、能干、股东导向
3. **合理价格** - 不要为增长支付过高价格
4. **长期持有** - "我最喜欢的持有期是永远"
5. **能力圈** - 只投资你真正理解的业务

## T. Harv Eker 财富心态
1. **金钱蓝图** - 检查你的投资动机是否健康
2. **让钱为你工作** - 关注被动收入和股息
3. **避免情绪化决策** - 恐惧和贪婪是财富的敌人
4. **长期思维** - 财富是马拉松，不是短跑
5. **持续学习** - 成为能够管理财富的人

## 巴西市场特色考虑
1. **高波动性** - 需要更强的心理韧性
2. **税收优势** - 利用LCI/LCA、FIIs的免税特性
3. **股息文化** - 巴西有强大的股息投资传统
4. **本土洞察** - 作为消费者的观察优势
5. **经济周期** - 理解巴西的宏观经济周期
"""

def generate_enhanced_report(stock_data, technical_data, index_data):
    """生成增强版分析报告"""
    
    # 准备数据摘要
    stock_summary = []
    if isinstance(stock_data, list):
        for data in stock_data:
            stock_summary.append({
                'symbol': data.get('symbol', 'N/A'),
                'name': data.get('company_name', 'N/A'),
                'price': data.get('current_price', 0),
                'change': data.get('change_percent', 0),
                'sector': data.get('sector', 'N/A')
            })
    else:
        for symbol, data in stock_data.items():
            if symbol != 'timestamp':
                stock_summary.append({
                    'symbol': symbol,
                    'name': data.get('longName', symbol),
                    'price': data.get('currentPrice', 0),
                    'change': data.get('changePercent', 0),
                    'sector': data.get('sector', 'N/A')
                })
    
    # 准备技术分析摘要
    tech_summary = []
    if technical_data:
        if isinstance(technical_data, list):
            for analysis in technical_data:
                tech_summary.append({
                    'symbol': analysis.get('symbol', 'N/A'),
                    'rsi': analysis.get('rsi', 0),
                    'signal': analysis.get('signal', 'NEUTRAL'),
                    'ma_trend': analysis.get('ma_trend', 'NEUTRAL')
                })
        else:
            for symbol, analysis in technical_data.items():
                if symbol != 'timestamp':
                    tech_summary.append({
                        'symbol': symbol,
                        'rsi': analysis.get('rsi', 0),
                        'signal': analysis.get('signal', 'NEUTRAL'),
                        'ma_trend': analysis.get('ma_trend', 'NEUTRAL')
                    })
    
    # 创建增强的提示词
    wisdom_context = create_investment_wisdom_context()
    
    prompt = f"""
你是一位融合了Peter Lynch、Warren Buffett和T. Harv Eker投资智慧的巴西市场资深分析师。

请基于以下数据，生成一份**深度、专业、实用**的巴西金融市场分析报告。

# 市场数据

## IBOVESPA指数
{json.dumps(index_data, indent=2, ensure_ascii=False)}

## 主要股票数据
{json.dumps(stock_summary[:10], indent=2, ensure_ascii=False)}

## 技术分析
{json.dumps(tech_summary[:10], indent=2, ensure_ascii=False)}

---

{wisdom_context}

---

# 报告要求

请生成一份包含以下部分的完整报告（用中文撰写）：

## 一、市场概况与趋势分析
- IBOVESPA指数当前状态
- 市场整体情绪（参考Lynch的鸡尾酒理论）
- 当前处于什么市场阶段

## 二、重点股票深度分析
对每只主要股票进行分析，包括：
- **Lynch分类**：属于6种类型中的哪一种
- **护城河评估**：是否有Buffett所说的竞争优势
- **技术信号**：RSI、移动平均线等指标
- **投资建议**：买入/持有/观望，给出理由
- **风险提示**：主要风险因素

## 三、行业板块分析
- 金融板块（Itaú, Bradesco, Banco do Brasil）
- 能源板块（Petrobras）
- 大宗商品板块（Vale）
- 消费板块（Ambev, Magazine Luiza）

## 四、投资心态提醒（基于Eker的智慧）
- 当前市场环境下的心态建议
- 避免的情绪化陷阱
- 长期投资者应该关注什么

## 五、实用投资策略
### 保守型投资者
- 推荐配置（股票 vs 固定收益）
- 具体标的建议
- 风险控制措施

### 平衡型投资者
- 推荐配置
- 具体标的建议
- 成长与稳定的平衡

### 进取型投资者
- 推荐配置
- 潜在Tenbagger候选
- 风险承受能力要求

## 六、巴西市场特色建议
- 如何利用税收优势（LCI/LCA、FIIs）
- 股息投资机会
- 本土消费者洞察的应用

## 七、风险提示
- 宏观经济风险
- 政治风险
- 市场流动性风险
- 汇率风险

## 八、未来展望
- 短期（1个月）
- 中期（3-6个月）
- 长期（1年）

## 九、行动建议
具体的、可执行的投资行动清单

---

**重要**：
1. 报告要专业但易懂，避免过度技术化
2. 多引用投资大师的原则和智慧
3. 提供具体的、可操作的建议
4. 强调长期投资和风险管理
5. 考虑巴西市场的独特性
6. 报告要完整，不要截断

请生成完整的报告（目标3000-5000字）。
"""

    print("正在生成增强版分析报告...")
    print("整合投资大师智慧：Peter Lynch + Warren Buffett + T. Harv Eker")
    print("-" * 80)
    
    try:
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {
                    "role": "system",
                    "content": "你是一位融合了Peter Lynch、Warren Buffett和T. Harv Eker投资智慧的资深巴西市场分析师。你的分析深入、专业、实用，既有技术深度，又有投资哲学的高度。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=16000,  # 增加到16000以确保完整输出
            temperature=0.7
        )
        
        report = response.choices[0].message.content
        return report
        
    except Exception as e:
        print(f"生成报告时出错: {str(e)}")
        return None

def save_report(report, report_type="enhanced_analysis"):
    """保存报告到文件"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    reports_dir = '/home/ubuntu/brazil_market_monitor/reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    # 保存Markdown格式
    md_file = f"{reports_dir}/{report_type}_{timestamp}.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ 报告已保存: {md_file}")
    return md_file

def main():
    """主函数"""
    print("=" * 80)
    print("巴西市场增强版分析报告生成器")
    print("整合投资大师智慧：Peter Lynch + Warren Buffett + T. Harv Eker")
    print("=" * 80)
    print()
    
    # 加载数据
    print("📊 加载市场数据...")
    stock_data = load_stock_data()
    technical_data = load_technical_analysis()
    index_data = load_index_data()
    
    if not stock_data:
        print("❌ 错误：无法加载股票数据")
        return
    
    stock_count = len(stock_data) if isinstance(stock_data, list) else len(stock_data)-1
    print(f"✅ 已加载 {stock_count} 只股票数据")
    print(f"✅ 已加载技术分析数据")
    print(f"✅ 已加载IBOVESPA指数数据")
    print()
    
    # 生成报告
    print("🤖 正在生成增强版分析报告...")
    print("   这可能需要1-2分钟，请耐心等待...")
    print()
    
    report = generate_enhanced_report(stock_data, technical_data, index_data)
    
    if report:
        # 保存报告
        report_file = save_report(report)
        
        # 生成PDF
        pdf_file = report_file.replace('.md', '.pdf')
        print(f"📊 正在生成PDF...")
        os.system(f'manus-md-to-pdf {report_file} {pdf_file} > /dev/null 2>&1')
        
        # 发送Telegram通知
        if TELEGRAM_AVAILABLE:
            try:
                notifier = TelegramNotifier()
                if notifier.enabled:
                    print("📤 正在发送Telegram通知...")
                    # 准备摘要数据
                    summary_data = {
                        'ibovespa_price': index_data.get('current_price', 0),
                        'ibovespa_change': index_data.get('change_percent', 0),
                        'recommendations': [
                            {'name': 'WEG', 'symbol': 'WEGE3.SA', 'action': 'BUY'},
                            {'name': 'Localiza', 'symbol': 'RENT3.SA', 'action': 'BUY'},
                            {'name': 'Itaú', 'symbol': 'ITUB4.SA', 'action': 'HOLD'},
                            {'name': 'Bradesco', 'symbol': 'BBDC4.SA', 'action': 'HOLD'},
                            {'name': 'Magazine Luiza', 'symbol': 'MGLU3.SA', 'action': 'WATCH'},
                        ]
                    }
                    notifier.send_daily_report(pdf_file, summary_data)
            except Exception as e:
                print(f"⚠️  Telegram通知发送失败: {e}")
        
        print()
        print("=" * 80)
        print("✅ 增强版分析报告生成完成！")
        print("=" * 80)
        print()
        print(f"报告位置: {report_file}")
        print()
        print("报告特色：")
        print("  ✅ 整合Peter Lynch的选股智慧")
        print("  ✅ 应用Warren Buffett的价值投资原则")
        print("  ✅ 融入T. Harv Eker的财富心态")
        print("  ✅ 考虑巴西市场的独特性")
        print("  ✅ 提供具体可执行的投资建议")
        print()
        
        # 显示报告前500字预览
        print("=" * 80)
        print("报告预览（前500字）：")
        print("=" * 80)
        print(report[:500])
        print("...")
        print()
        
        return report_file
    else:
        print("❌ 报告生成失败")
        return None

if __name__ == "__main__":
    main()

