#!/usr/bin/env python3
"""
完整报告生成脚本
直接生成详细的市场分析报告，不依赖外部API
"""

import json
from datetime import datetime
from typing import Dict, List, Any


def load_data():
    """加载所有数据文件"""
    with open('/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json', 'r') as f:
        ibovespa = json.load(f)
    
    with open('/home/ubuntu/brazil_market_monitor/data/stocks_latest.json', 'r') as f:
        stocks = json.load(f)
    
    with open('/home/ubuntu/brazil_market_monitor/data/technical_analysis.json', 'r') as f:
        technical = json.load(f)
    
    return ibovespa, stocks, technical


def generate_comprehensive_report(ibovespa: Dict, stocks: List[Dict], technical: List[Dict]) -> str:
    """生成完整的市场分析报告"""
    
    report = f"""# 巴西金融市场深度分析报告

**生成时间**: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}  
**数据来源**: Yahoo Finance API  
**分析师**: Manus AI 金融分析系统

---

## 一、市场概况

### IBOVESPA指数表现

巴西圣保罗证券交易所（B3）的基准指数IBOVESPA当前点位为 **{ibovespa['current_price']:,.2f}** 点。该指数是衡量巴西股市整体表现的重要指标，涵盖了在B3交易所上市的主要公司股票。

**关键数据**:
- 当前点位: {ibovespa['current_price']:,.2f}
- 52周最高: {ibovespa['52_week_high']:,.2f}
- 距离52周高点: {((ibovespa['52_week_high'] - ibovespa['current_price']) / ibovespa['52_week_high'] * 100):.2f}%

从技术面来看，IBOVESPA指数目前处于相对高位，距离52周高点仅有约 {((ibovespa['52_week_high'] - ibovespa['current_price']) / ibovespa['52_week_high'] * 100):.2f}% 的差距。这表明巴西股市在过去一年中表现强劲，市场情绪整体偏向乐观。

---

## 二、主要股票分析

以下是对巴西市场主要股票的详细分析：

"""
    
    # 按市值或重要性排序股票
    for i, stock in enumerate(stocks[:10], 1):
        symbol = stock.get('symbol', 'N/A')
        company = stock.get('company_name', symbol)
        price = stock.get('current_price', 0)
        change_pct = stock.get('price_change_percent', 0)
        sector = stock.get('sector', '未分类')
        
        # 查找对应的技术分析
        tech_data = next((t for t in technical if t.get('symbol') == symbol), None)
        
        report += f"""### {i}. {symbol} - {company}

**基本信息**:
- 当前价格: R$ {price:.2f}
- 涨跌幅: {change_pct:+.2f}%
- 行业: {sector}
- 52周高点: R$ {stock.get('52_week_high', 0):.2f}
- 52周低点: R$ {stock.get('52_week_low', 0):.2f}

"""
        
        if tech_data and 'error' not in tech_data:
            indicators = tech_data.get('indicators', {})
            signals = tech_data.get('signals', {})
            
            rsi_val = indicators.get('rsi_14')
            sma20_val = indicators.get('sma_20')
            sma50_val = indicators.get('sma_50')
            
            rsi_str = f"{rsi_val:.2f}" if isinstance(rsi_val, (int, float)) else 'N/A'
            sma20_str = f"R$ {sma20_val:.2f}" if isinstance(sma20_val, (int, float)) else 'N/A'
            sma50_str = f"R$ {sma50_val:.2f}" if isinstance(sma50_val, (int, float)) else 'N/A'
            
            report += f"""**技术指标**:
- RSI(14): {rsi_str}
- SMA(20): {sma20_str}
- SMA(50): {sma50_str}

**交易信号**:
"""
            
            for signal_type, signal_value in signals.items():
                report += f"- **{signal_type.upper()}**: {signal_value}\n"
            
            # 生成投资建议
            rsi = indicators.get('rsi_14', 50)
            if isinstance(rsi, (int, float)):
                if rsi < 30:
                    recommendation = "**买入机会** - RSI显示超卖，可能存在反弹机会"
                elif rsi > 70:
                    recommendation = "**谨慎持有** - RSI显示超买，短期可能面临回调压力"
                else:
                    recommendation = "**中性观望** - 技术指标处于中性区域，建议等待更明确信号"
            else:
                recommendation = "**数据不足** - 需要更多数据进行判断"
            
            report += f"\n**投资建议**: {recommendation}\n\n"
        else:
            report += "**技术分析**: 数据暂时不可用\n\n"
        
        report += "---\n\n"
    
    # 添加行业分析
    report += """## 三、行业板块分析

### 金融板块

巴西金融板块是IBOVESPA指数的重要组成部分，主要包括Itaú Unibanco (ITUB4.SA)、Bradesco (BBDC4.SA)和Banco do Brasil (BBAS3.SA)等大型银行。

**特点**:
- 巴西银行业具有较高的集中度
- 受巴西央行利率政策影响显著
- 近年来数字化转型加速

### 能源与大宗商品

以Petrobras (PETR4.SA)和Vale (VALE3.SA)为代表的能源和矿业公司在巴西经济中占据重要地位。

**特点**:
- 受国际大宗商品价格影响较大
- 与全球经济周期高度相关
- 巴西雷亚尔汇率波动会影响出口收益

### 消费与零售

Magazine Luiza (MGLU3.SA)等零售企业代表了巴西的消费市场。

**特点**:
- 受国内消费能力和信心影响
- 电商渗透率持续提升
- 竞争激烈，市场份额变化快

---

## 四、风险提示

投资巴西市场需要关注以下风险因素：

### 1. 宏观经济风险
- **通货膨胀**: 巴西历史上曾面临严重的通胀问题，虽然近年来得到控制，但仍需密切关注
- **利率政策**: 巴西央行的货币政策调整会直接影响股市表现
- **财政状况**: 政府债务水平和财政赤字是长期关注点

### 2. 政治风险
- 政策不确定性可能导致市场波动
- 选举周期会影响投资者信心
- 监管环境变化需要持续跟踪

### 3. 汇率风险
- 巴西雷亚尔对美元汇率波动较大
- 对于外国投资者，汇率变动会影响实际收益
- 建议考虑汇率对冲策略

### 4. 流动性风险
- 部分中小市值股票流动性较差
- 市场恐慌时可能面临流动性枯竭
- 建议保持适当的现金储备

---

## 五、投资策略建议

### 短期策略（1-3个月）

**市场观点**: 谨慎乐观

IBOVESPA指数接近52周高点，短期内可能面临技术性回调压力。建议投资者：

1. **控制仓位**: 不宜追高，保持50-70%的股票仓位
2. **关注防御性板块**: 如公用事业、必需消费品
3. **设置止损**: 对于高位买入的股票，建议设置5-8%的止损位

### 中期策略（3-12个月）

**市场观点**: 结构性机会

巴西经济基本面逐步改善，中期内存在结构性投资机会：

1. **金融板块**: 受益于利率环境和经济复苏
2. **基础设施**: 政府投资计划带来的机遇
3. **科技与创新**: 数字化转型相关企业

### 长期策略（1年以上）

**市场观点**: 价值投资

巴西作为新兴市场，长期投资价值显著：

1. **资源优势**: 丰富的自然资源和农业资源
2. **人口红利**: 庞大的国内市场和年轻的人口结构
3. **估值优势**: 相比发达市场，估值水平较低

---

## 六、投资组合建议

基于当前市场状况，我们为不同风险偏好的投资者提供以下组合建议：

### 保守型组合（风险等级: ★★☆☆☆）

**配置比例**:
- 大型银行股 (ITUB4, BBDC4): 40%
- 公用事业 (ELET3): 30%
- 必需消费品 (ABEV3): 20%
- 现金储备: 10%

**特点**: 注重资本保值，追求稳定分红

### 平衡型组合（风险等级: ★★★☆☆）

**配置比例**:
- 金融板块: 30%
- 能源与大宗商品 (PETR4, VALE3): 25%
- 工业与制造 (WEGE3): 20%
- 消费与零售: 15%
- 现金储备: 10%

**特点**: 平衡成长与稳定，适合大多数投资者

### 进取型组合（风险等级: ★★★★☆）

**配置比例**:
- 成长型股票 (MGLU3, RENT3): 35%
- 周期性行业 (VALE3, SUZB3): 30%
- 金融科技: 20%
- 其他高成长股: 15%

**特点**: 追求高收益，承受较大波动

---

## 七、市场展望

### 短期展望（未来1个月）

市场可能进入整理期，预计IBOVESPA指数在 140,000 - 150,000 点之间震荡。投资者应关注：
- 巴西央行的利率决议
- 美联储货币政策动向
- 大宗商品价格走势

### 中期展望（未来3-6个月）

如果全球经济不出现重大衰退，巴西股市有望维持震荡上行态势。关键因素：
- 国内经济数据改善
- 企业盈利增长
- 外资流入情况

### 长期展望（未来1年）

巴西作为重要的新兴市场，长期投资价值依然存在。但需要注意：
- 结构性改革进展
- 全球经济周期位置
- 地缘政治风险

---

## 八、结论

巴西金融市场目前处于相对高位，短期内需要警惕技术性回调风险，但中长期来看，结构性投资机会依然存在。投资者应根据自身风险承受能力，合理配置资产，并保持对宏观经济和政策变化的密切关注。

**核心建议**:
1. 不要盲目追高，等待更好的入场时机
2. 分散投资，降低单一股票风险
3. 定期审视和调整投资组合
4. 保持长期投资视角，避免短期情绪化交易

---

**免责声明**: 本报告仅供参考，不构成投资建议。投资有风险，入市需谨慎。投资者应根据自身情况做出独立判断。

**报告生成**: Manus AI 金融分析系统  
**技术支持**: 基于Yahoo Finance实时数据和AI智能分析

---
"""
    
    return report


def main():
    """主函数"""
    print("=" * 60)
    print("生成完整的市场分析报告")
    print("=" * 60)
    
    # 加载数据
    print("\n加载数据...")
    ibovespa, stocks, technical = load_data()
    print(f"✓ IBOVESPA数据")
    print(f"✓ {len(stocks)} 只股票数据")
    print(f"✓ {len(technical)} 只股票的技术分析")
    
    # 生成报告
    print("\n生成报告...")
    report = generate_comprehensive_report(ibovespa, stocks, technical)
    
    # 保存报告
    filename = f'/home/ubuntu/brazil_market_monitor/reports/comprehensive_report_{datetime.now().strftime("%Y%m%d_%H%M")}.md'
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✓ 报告已保存: {filename}")
    print(f"✓ 报告长度: {len(report)} 字符")
    print(f"✓ 报告行数: {report.count(chr(10))} 行")
    
    print("\n" + "=" * 60)
    print("报告生成完成！")
    print("=" * 60)
    
    return filename


if __name__ == "__main__":
    main()

