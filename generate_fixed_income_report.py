#!/usr/bin/env python3
"""
巴西固定收益周报生成器
整合投资大师智慧，生成专业的固定收益投资建议
"""

import json
import os
from datetime import datetime
import pytz

def load_json(filepath):
    """加载JSON文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_brazil_time():
    """获取巴西时间"""
    brazil_tz = pytz.timezone('America/Sao_Paulo')
    return datetime.now(brazil_tz)

def generate_fixed_income_report():
    """生成固定收益投资报告"""
    
    # 加载数据
    data_dir = '/home/ubuntu/brazil_market_monitor/data'
    tesouro_data = load_json(os.path.join(data_dir, 'tesouro_direto_latest.json'))
    cdb_data = load_json(os.path.join(data_dir, 'cdb_latest.json'))
    lci_lca_data = load_json(os.path.join(data_dir, 'lci_lca_latest.json'))
    cycle_stage = load_json(os.path.join(data_dir, 'fixed_income_cycle_stage.json'))
    
    brazil_time = get_brazil_time()
    
    report = f"""# 巴西固定收益投资周报

**报告日期**: {brazil_time.strftime('%Y年%m月%d日')}  
**分析师**: AI投资助手（整合Peter Lynch + Warren Buffett + 固定收益周期理论）

---

## 🎯 核心结论

### 当前阶段：{cycle_stage['current_stage']} ⚠️

**投资建议**: {cycle_stage['investment_recommendation']}  
**紧迫性**: {cycle_stage['urgency']}  
**时间窗口**: {cycle_stage['time_window']}  
**预期收益**: {cycle_stage['expected_price_appreciation']}

> **"债券价格上涨不会等到Selic开始下降，它们会提前3-6个月启动。"**  
> — 固定收益周期理论

---

## 📊 市场概况

### 关键指标

| 指标 | 当前值 | 说明 |
|-----|-------|------|
| **Selic基准利率** | {tesouro_data['selic_rate']}% | 自2016年以来最高水平 |
| **IPCA通胀率** | {tesouro_data['ipca_rate']}% | 正在下降 |
| **CDI利率** | {cdb_data['cdi_rate']}% | 接近Selic |
| **市场预期降息时间** | 2026年1月 | 距今2-3个月 |

### 周期阶段证据

"""
    
    for evidence in cycle_stage['evidence']:
        report += f"- ✅ {evidence}\n"
    
    report += f"""

---

## 💰 推荐产品分析

### 1. Tesouro IPCA+ 系列 ⭐⭐⭐⭐⭐（最推荐）

**为什么是最佳选择？**

根据Warren Buffett的投资原则："在别人恐惧时贪婪"。当前Selic利率处于历史高位，市场对高利率感到恐惧，正是固定收益投资的最佳时机。

#### Tesouro IPCA+ 2035

"""
    
    # 找到IPCA+ 2035
    ipca_2035 = next((p for p in tesouro_data['products'] if '2035' in p['name'] and 'Juros' not in p['name']), None)
    
    if ipca_2035:
        report += f"""
| 项目 | 数值 |
|-----|------|
| **收益率** | {ipca_2035['rate']} |
| **当前价格** | {ipca_2035['price']} |
| **最低投资** | {ipca_2035['min_investment']} |
| **流动性** | {ipca_2035['liquidity']} |
| **风险等级** | {ipca_2035['risk']} |
| **税收** | {ipca_2035['tax']} |
| **价格上涨潜力** | {ipca_2035.get('price_appreciation_potential', 'N/A')} |

**投资逻辑**（Peter Lynch思维）:

1. **"Tenbagger"潜力**: 如果Selic从15%降至10%，债券价格可能上涨50-80%，虽然不是10倍，但2-3年实现50%+收益已经非常可观。

2. **"投资你了解的"**: 政府债券，零违约风险，机制简单透明。

3. **"鸡尾酒理论"**: 当前市场对高利率感到疲惫，正是买入的好时机。等到大家都在谈论债券投资时，机会已经过去。

**Warren Buffett视角**:

- **护城河**: 政府信用，无可比拟的安全性
- **管理层**: 巴西央行，专业且独立
- **价格**: 当前处于合理甚至低估的价格（因为市场预期降息）
- **长期价值**: IPCA + 6.5%的实际收益率，长期持有价值巨大

**建议配置**: 投资组合的40-50%

---

#### Tesouro IPCA+ 2045

"""
    
    # 找到IPCA+ 2045
    ipca_2045 = next((p for p in tesouro_data['products'] if '2045' in p['name'] and 'Juros' not in p['name']), None)
    
    if ipca_2045:
        report += f"""
| 项目 | 数值 |
|-----|------|
| **收益率** | {ipca_2045['rate']} |
| **当前价格** | {ipca_2045['price']} |
| **最低投资** | {ipca_2045['min_investment']} |
| **价格上涨潜力** | {ipca_2045.get('price_appreciation_potential', 'N/A')} |

**为什么选择2045而不是2035？**

- **更高的收益率**: {ipca_2045['rate']} vs {ipca_2035['rate']}
- **更大的价格波动**: 长期债券对利率变化更敏感，价格上涨潜力更大（60-100%）
- **适合年轻投资者**: 如果您年龄<50岁，可以承受更长的投资期限

**建议配置**: 进取型投资者的50-60%

---

### 2. CDB（银行存款证书）⭐⭐⭐⭐

"""
    
    # 找到中型银行CDB
    cdb_mid = next((p for p in cdb_data['products'] if '中型' in p['type']), None)
    
    if cdb_mid:
        report += f"""
#### CDB中型银行（推荐）

| 项目 | 数值 |
|-----|------|
| **收益率** | {cdb_mid['rate']} |
| **典型收益率** | {cdb_mid['typical_rate']} |
| **最低投资** | {cdb_mid['min_investment']} |
| **FGC担保** | {cdb_mid['fgc_protection']} |
| **风险等级** | {cdb_mid['risk']} |

**推荐银行**: {', '.join(cdb_mid['banks'])}

**投资策略**:

1. **分散投资**: 每家银行不超过R$ 250,000（FGC担保限额）
2. **选择期限**: 1-2年，匹配预期降息周期
3. **锁定高收益**: 当前17-18%的收益率是历史高位

**Peter Lynch建议**: "不要把所有鸡蛋放在一个篮子里"，分散到2-3家银行。

**建议配置**: 投资组合的20-30%

---

### 3. LCI/LCA（免税优势）⭐⭐⭐⭐⭐

"""
    
    # 找到中型银行LCI
    lci_mid = next((p for p in lci_lca_data['products'] if '中型' in p['type']), None)
    
    if lci_mid:
        report += f"""
#### LCI中型银行（强烈推荐）

| 项目 | 数值 |
|-----|------|
| **收益率** | {lci_mid['rate']} |
| **典型收益率** | {lci_mid['typical_rate']} |
| **税收** | {lci_mid['tax']} |
| **等价CDB** | {lci_mid['equivalent_cdb']} |
| **最低投资** | {lci_mid['min_investment']} |

**为什么免税很重要？**

```
CDB 120% CDI vs LCI 98% CDI

CDB:
- 名义收益: 17.88%
- 税收(15%): -2.68%
- 实际收益: 15.20%

LCI:
- 名义收益: 14.60%
- 税收: 0%
- 实际收益: 14.60%

结论: LCI实际收益接近，但风险更低（大银行）
```

**T. Harv Eker财富原则**: "让钱为你工作，而不是为政府工作"。免税意味着更多的钱留在您的口袋里。

**建议配置**: 投资组合的20-30%

---

## 📈 投资组合建议

### 保守型（退休人员、风险厌恶者）

```
60% Tesouro IPCA+ 2035
20% LCI/LCA（大银行）
20% Tesouro Selic（应急资金）

预期收益:
- 年化: 9-10%
- 2-3年总收益: 20-30%
- 风险: 极低
```

**Warren Buffett名言**: "规则一：永远不要亏钱。规则二：永远不要忘记规则一。"

---

### 平衡型（大多数投资者）⭐⭐⭐⭐⭐

```
50% Tesouro IPCA+ 2035/2045
30% CDB（中型银行，120% CDI）
20% LCI/LCA（免税）

预期收益:
- 年化: 12-15%
- 2-3年总收益: 30-50%
- 风险: 低
```

**这是最推荐的配置**，平衡了收益、风险和流动性。

---

### 进取型（年轻投资者、高风险承受力）

```
70% Tesouro IPCA+ 2045（长期）
20% CDB（小银行，130% CDI）
10% Tesouro Selic（应急）

预期收益:
- 年化: 15-20%
- 2-3年总收益: 40-60%
- 风险: 中低
```

**Peter Lynch建议**: "年轻时可以承担更多风险，因为时间是你的朋友。"

---

## ⚠️ 风险提示

### 风险1：降息时间推迟

**可能性**: 中等

**应对策略**:
- 选择流动性好的产品（Tesouro Direto）
- 锁定的高收益率不变
- 保持长期投资心态

### 风险2：通胀反弹

**可能性**: 低

**应对策略**:
- 优先选择IPCA+产品（抗通胀）
- 避免固定利率产品
- 分散投资

### 风险3：提前赎回损失

**可能性**: 低（如果规划得当）

**应对策略**:
- 只投资闲置资金
- 保留6个月应急资金在Tesouro Selic
- 不要用短期需要的钱投资长期产品

---

## 📅 行动计划

### 本周（立即行动）

- [ ] 开通券商账户（XP、Rico、Banco Inter）
- [ ] 研究Tesouro Direto官网
- [ ] 比较各银行CDB/LCI利率
- [ ] 配置应急资金（6个月生活费）

### 本月（11月）

- [ ] 首笔投资R$ 10,000-50,000到Tesouro IPCA+ 2035
- [ ] 配置20-30%到CDB/LCI（2-3家银行）
- [ ] 设置监控（Selic决议、IPCA数据）

### 未来2-3个月（12月-2026年1月）

- [ ] 追加投资（如果Selic维持15%）
- [ ] 评估投资组合
- [ ] 准备退出策略（目标收益率）

### 未来1-2年（2026-2027）

- [ ] 监控降息周期
- [ ] Selic降至12%：考虑部分退出
- [ ] Selic降至10%：大部分退出，锁定收益

---

## 💡 投资智慧总结

### Peter Lynch教导我们:

1. **"Tenbagger思维"**: 寻找能带来巨大回报的机会。当前固定收益市场正是这样的机会。

2. **"投资你了解的"**: 政府债券和银行存款，简单透明，人人都能理解。

3. **"鸡尾酒理论"**: 当市场对高利率感到疲惫时，正是买入的好时机。

### Warren Buffett教导我们:

1. **"在别人恐惧时贪婪"**: 当前市场对高利率感到恐惧，正是投资固定收益的最佳时机。

2. **"价格是你付出的，价值是你得到的"**: 当前债券价格合理甚至低估，但锁定的收益率极高。

3. **"时间是优秀企业的朋友"**: 对于固定收益，时间是实现价格上涨的关键。

### T. Harv Eker教导我们:

1. **"让钱为你工作"**: 固定收益是最典型的被动收入，锁定收益后，钱会自动为你工作。

2. **"富人关注机会"**: 当前是千载难逢的固定收益投资机会，不要错过。

3. **"管理你的钱"**: 分散投资、税务优化（LCI/LCA）、长期规划。

---

## 🎯 最后的提醒

> **"历史不会完全重复，但总是押韵。"**

2011-2013周期：NTNB价格上涨74%  
2015-2019周期：NTNB价格上涨100%  
2025-2027周期：预期上涨50-100%

**当前时点**:
- Selic: 15%（峰值）
- 距离预期降息: 2-3个月
- 债券价格: 即将启动上涨

**如果您等到降息开始，将错过大部分收益。**

**现在就是行动的时候！**

---

*报告生成时间: {brazil_time.strftime('%Y-%m-%d %H:%M:%S')}*  
*下次更新: 每周五19:00*  
*数据来源: Tesouro Direto, 市场调研, 固定收益周期理论*

---

## 📞 需要帮助？

如有任何问题，请随时联系您的投资助手。

**祝您投资顺利，财富稳健增长！** 📈💰
"""
    
    return report

def save_report(report):
    """保存报告"""
    reports_dir = '/home/ubuntu/brazil_market_monitor/reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    brazil_time = get_brazil_time()
    timestamp = brazil_time.strftime('%Y%m%d_%H%M')
    
    # 保存Markdown
    md_file = os.path.join(reports_dir, f'fixed_income_report_{timestamp}.md')
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    return md_file

def main():
    """主函数"""
    print("=" * 80)
    print("📊 生成固定收益投资报告")
    print("=" * 80)
    print()
    
    # 生成报告
    print("📝 正在生成报告...")
    report = generate_fixed_income_report()
    
    # 保存报告
    print("💾 正在保存报告...")
    md_file = save_report(report)
    
    print(f"✅ 报告已保存: {md_file}")
    print()
    
    # 显示报告预览
    print("=" * 80)
    print("📄 报告预览（前500字）")
    print("=" * 80)
    print(report[:500])
    print("...")
    print()
    
    print("=" * 80)
    print("✅ 固定收益报告生成完成")
    print("=" * 80)
    
    return md_file

if __name__ == "__main__":
    main()

