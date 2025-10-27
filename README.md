# 巴西投资助手 - Brazil Market Monitor

24小时自动化巴西股票和固定收益市场监控系统

## 🎯 功能特色

### 股票市场监控
- IBOVESPA指数实时跟踪
- 14只主要巴西股票分析
- 技术指标分析（RSI, MACD, 移动平均线, 布林带）
- AI投资建议（整合Peter Lynch + Warren Buffett + T. Harv Eker智慧）

### 固定收益市场监控
- Tesouro Direto（6种产品）
- CDB（3种类型）
- LCI/LCA（3种类型）
- 固定收益周期阶段分析
- 投资时机判断

### 自动化通知
- Telegram即时推送
- 每周市场总结
- 智能预警（市场异常时）

## 📦 安装和配置

### 1. 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/brazil-market-monitor.git
cd brazil-market-monitor
```

### 2. 配置环境变量

```bash
# Telegram配置
export TELEGRAM_BOT_TOKEN='your_bot_token'
export TELEGRAM_CHAT_ID='your_chat_id'

# 可选：添加到 ~/.bashrc 以持久化
echo "export TELEGRAM_BOT_TOKEN='your_bot_token'" >> ~/.bashrc
echo "export TELEGRAM_CHAT_ID='your_chat_id'" >> ~/.bashrc
```

### 3. 安装依赖

```bash
pip3 install yfinance pandas numpy requests pytz
```

### 4. 创建必要的目录

```bash
mkdir -p data reports
```

## 🚀 使用方法

### 手动运行

#### 股票市场分析

```bash
# 获取股票数据
python3 fetch_stock_data.py

# 生成技术分析
python3 technical_analysis.py

# 生成完整报告（包含AI分析）
python3 generate_enhanced_report.py
```

#### 固定收益分析

```bash
# 获取固定收益数据
python3 fetch_fixed_income_data.py

# 生成固定收益报告
python3 generate_fixed_income_report.py
```

#### 每周总结

```bash
python3 generate_weekly_summary.py
```

### 定时任务运行

在Manus中配置定时任务，使用以下命令：

```bash
cd /tmp && \
gh repo clone YOUR_USERNAME/brazil-market-monitor && \
cd brazil-market-monitor && \
export TELEGRAM_BOT_TOKEN='YOUR_TOKEN' && \
export TELEGRAM_CHAT_ID='YOUR_CHAT_ID' && \
pip3 install -q yfinance pandas numpy requests pytz && \
python3 generate_weekly_summary.py
```

## 📊 文件结构

```
brazil-market-monitor/
├── README.md                          # 本文件
├── .gitignore                         # Git忽略规则
│
├── fetch_stock_data.py                # 股票数据获取
├── fetch_stock_data_v2.py             # 股票数据获取（改进版）
├── technical_analysis.py              # 技术指标分析
├── investment_advisor.py              # AI投资建议生成
├── generate_enhanced_report.py        # 增强版报告生成器
├── generate_weekly_summary.py         # 每周总结生成器
│
├── fetch_fixed_income_data.py         # 固定收益数据获取
├── generate_fixed_income_report.py    # 固定收益报告生成
│
├── telegram_notifier.py               # Telegram通知模块
├── mcp_notion_integration.py          # Notion集成（可选）
│
├── data/                              # 数据目录（不纳入版本控制）
│   ├── stocks_latest.json
│   ├── technical_analysis.json
│   ├── tesouro_direto_latest.json
│   └── ...
│
└── reports/                           # 报告目录（不纳入版本控制）
    ├── enhanced_analysis_*.md
    ├── enhanced_analysis_*.pdf
    ├── fixed_income_report_*.md
    └── ...
```

## 🧠 投资智慧

本系统整合了以下投资大师的智慧：

### Peter Lynch
- Tenbagger思维（寻找10倍股）
- 股票分类法（6种类型）
- "投资你了解的公司"
- 鸡尾酒理论（市场阶段判断）

### Warren Buffett
- 护城河分析
- 价值投资原则
- "在别人恐惧时贪婪"
- 长期持有优质公司

### T. Harv Eker
- 金钱蓝图
- 让钱为你工作
- 财富心态
- 17个财富档案

### 固定收益周期理论
- Selic利率周期
- 债券价格与利率反向关系
- 投资时机判断
- 历史回报分析

## 📈 投资组合建议

### 平衡型（推荐）

```
固定收益 50%:
  - 30% Tesouro IPCA+ 2035/2045
  - 15% CDB（中型银行）
  - 5% LCI/LCA（免税）

股票 40%:
  - 20% 优质股票（WEG, Localiza, Itaú）
  - 10% 潜在Tenbagger
  - 10% IBOVESPA ETF

现金 10%:
  - 应急资金

预期收益: 12-18%/年
风险: 中低
```

## ⚠️ 风险提示

- 本系统仅供参考，不构成投资建议
- 投资有风险，入市需谨慎
- 请根据自身风险承受能力做出投资决策
- 建议咨询专业理财顾问

## 📞 支持

如有问题或建议，请通过以下方式联系：
- GitHub Issues
- Telegram

## 📄 许可证

MIT License

---

**祝您投资顺利！** 📈💰

