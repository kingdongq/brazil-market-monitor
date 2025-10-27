# 巴西金融市场监测系统 - 详细配置指南

## 目录
1. [快速开始](#1-快速开始)
2. [配置自动化调度](#2-配置自动化调度)
3. [配置MCP服务器集成](#3-配置mcp服务器集成)
4. [自定义配置](#4-自定义配置)
5. [常见问题](#5-常见问题)

---

## 1. 快速开始

### 1.1 首次运行测试

在配置任何自动化之前，建议您先手动运行一次，确保系统正常工作。

**步骤 1: 打开终端**

在Manus中打开一个新的终端会话。

**步骤 2: 运行主监测脚本**

```bash
cd /home/ubuntu/brazil_market_monitor
python3 main_monitor.py
```

**预期结果:**
- 系统会自动获取IBOVESPA指数和主要股票数据
- 执行技术分析（RSI、移动平均线、MACD等）
- 使用AI生成市场分析报告和投资建议
- 所有结果保存在 `data/` 和 `reports/` 目录下

**运行时间:** 约2-5分钟（取决于网络速度和API响应）

### 1.2 查看生成的报告

运行完成后，您可以查看生成的报告：

```bash
# 查看最新的市场分析报告
ls -lht /home/ubuntu/brazil_market_monitor/reports/

# 读取市场分析报告
cat /home/ubuntu/brazil_market_monitor/reports/market_analysis_*.md
```

---

## 2. 配置自动化调度

系统的核心价值在于自动化。您可以使用Manus的 `schedule` 工具来配置定时任务。

### 2.1 配置每日收盘分析（推荐）

这是最常用的配置，在每个交易日收盘后自动运行完整分析。

**巴西交易时间:**
- B3交易所交易时间：10:00 - 17:55 (巴西时间 GMT-3)
- 建议在收盘后30分钟运行，即 **18:30 巴西时间**

**时区转换:**
- 巴西时间 18:30 (GMT-3) = UTC 21:30

**Cron表达式:**
```
0 30 21 * * 1-5
```
- `0` - 秒
- `30` - 分钟
- `21` - 小时 (UTC)
- `*` - 每天
- `*` - 每月
- `1-5` - 周一到周五

**配置命令示例:**

在Manus中，您可以通过以下方式配置：

```python
# 使用schedule工具配置每日收盘分析
default_api.schedule(
    brief="配置巴西市场每日收盘分析任务",
    type="cron",
    repeat=True,
    name="Brazil Market Daily Report",
    cron="0 30 21 * * 1-5",
    prompt="""执行以下任务：
1. 进入目录 /home/ubuntu/brazil_market_monitor
2. 运行命令: python3 main_monitor.py --email YOUR_EMAIL@example.com
3. 系统将自动获取数据、分析并生成报告
4. 报告将保存到Notion并发送到指定邮箱
"""
)
```

**重要提示:** 将 `YOUR_EMAIL@example.com` 替换为您的实际邮箱地址。

### 2.2 配置盘中高频监测（可选）

如果您需要在交易时段内实时监控价格变动，可以配置高频监测。

**推荐频率:** 每15分钟

**配置命令示例:**

```python
default_api.schedule(
    brief="配置巴西市场盘中高频监测",
    type="interval",
    repeat=True,
    name="Brazil Market Intraday Monitor",
    interval=900,  # 900秒 = 15分钟
    prompt="""执行快速数据获取：
1. 进入目录 /home/ubuntu/brazil_market_monitor
2. 运行命令: python3 fetch_stock_data.py
3. 仅获取最新价格数据，不生成完整报告
"""
)
```

### 2.3 配置每周总结报告（可选）

在每周最后一个交易日生成周度总结。

**时间:** 每周五 19:00 巴西时间 = UTC 22:00

**Cron表达式:** `0 0 22 * * 5`

```python
default_api.schedule(
    brief="配置巴西市场每周总结报告",
    type="cron",
    repeat=True,
    name="Brazil Market Weekly Summary",
    cron="0 0 22 * * 5",
    prompt="""生成每周市场总结：
1. 进入目录 /home/ubuntu/brazil_market_monitor
2. 运行命令: python3 main_monitor.py --email YOUR_EMAIL@example.com
3. 生成本周市场回顾和投资组合表现分析
"""
)
```

---

## 3. 配置MCP服务器集成

系统已经集成了Notion、Asana和Gmail的MCP服务器。以下是配置说明：

### 3.1 Notion集成

**功能:** 自动将生成的报告保存到您的Notion工作区。

**配置状态:** ✅ 已集成，开箱即用

**使用方式:**
- 系统会自动调用 `notion-create-pages` 工具
- 报告会创建为独立的Notion页面
- 您可以在Notion中搜索"巴西市场"找到这些报告

**手动测试:**

```bash
cd /home/ubuntu/brazil_market_monitor
python3 mcp_notion_integration.py
```

### 3.2 Gmail集成

**功能:** 通过邮件发送市场报告。

**配置状态:** ✅ 已集成

**使用方式:**

在运行主脚本时添加 `--email` 参数：

```bash
python3 main_monitor.py --email your.email@example.com
```

**邮件内容包括:**
- 市场分析报告
- 投资组合建议
- 技术指标摘要

### 3.3 Asana集成

**功能:** 创建投资决策任务和跟踪。

**配置状态:** ⚠️ 框架已就绪，需要配置工作区

**配置步骤:**

1. 获取您的Asana工作区GID：

```bash
manus-mcp-cli tool call asana_list_workspaces --server asana --input '{}'
```

2. 在 `mcp_notion_integration.py` 中找到 `AsanaIntegration` 类，添加您的工作区GID。

3. 取消注释相关代码以启用任务创建功能。

---

## 4. 自定义配置

### 4.1 自定义关注的股票列表

编辑 `fetch_stock_data.py` 文件，修改 `major_stocks` 列表：

```python
self.major_stocks = [
    "PETR4.SA",  # Petrobras
    "VALE3.SA",  # Vale
    "ITUB4.SA",  # Itaú Unibanco
    # 添加您关注的其他股票
    "YOUR_STOCK.SA",
]
```

### 4.2 调整风险偏好

编辑 `main_monitor.py` 文件，在 `generate_investment_advice` 方法中修改：

```python
portfolio_advice = self.investment_advisor.generate_portfolio_advice(
    stocks_data,
    recommendations,
    risk_profile="激进"  # 可选: "保守", "中等", "激进"
)
```

### 4.3 修改AI模型

编辑 `investment_advisor.py`，在 `__init__` 方法中修改：

```python
def __init__(self, model: str = "gpt-4.1-mini"):  # 或 "gemini-2.5-flash"
```

可用模型：
- `gemini-2.5-flash` (默认，速度快)
- `gpt-4.1-mini` (更精确)
- `gpt-4.1-nano` (最快)

### 4.4 配置邮件接收人

**方法1: 命令行参数**

```bash
python3 main_monitor.py --email recipient@example.com
```

**方法2: 环境变量**

```bash
export RECIPIENT_EMAIL="recipient@example.com"
./run_daily_monitor.sh
```

**方法3: 修改脚本**

编辑 `run_daily_monitor.sh`，直接设置邮箱：

```bash
python3 main_monitor.py --email your.email@example.com
```

---

## 5. 常见问题

### Q1: 如何验证系统是否正常工作？

**A:** 运行以下测试命令：

```bash
# 测试数据获取
cd /home/ubuntu/brazil_market_monitor
python3 fetch_stock_data.py

# 检查是否生成了数据文件
ls -lh data/

# 应该看到 ibovespa_latest.json 和 stocks_latest.json
```

### Q2: 如何查看已配置的定时任务？

**A:** 目前Manus没有直接的命令查看所有定时任务。建议您在配置时做好记录，或者通过Asana创建一个任务列表来跟踪。

### Q3: 报告生成失败怎么办？

**A:** 检查以下几点：

1. **网络连接:** 确保能访问Yahoo Finance API
2. **API配额:** OpenAI API是否有足够的配额
3. **查看错误日志:**

```bash
python3 main_monitor.py 2>&1 | tee error.log
```

### Q4: 如何停止自动化任务？

**A:** 目前需要通过Manus的任务管理界面来停止或删除已配置的定时任务。

### Q5: 可以监测基金吗？

**A:** 系统框架已支持，但ANBIMA API需要单独注册。您可以：

1. 访问 https://developers.anbima.com.br 注册账号
2. 获取API密钥
3. 修改代码添加基金数据获取逻辑

### Q6: 数据多久更新一次？

**A:** 取决于您的配置：
- **实时监测:** 每15分钟
- **每日分析:** 每个交易日收盘后
- **手动运行:** 随时可以执行

---

## 6. 快速配置清单

完成以下步骤即可开始使用：

- [ ] **步骤1:** 手动运行测试 `python3 main_monitor.py`
- [ ] **步骤2:** 确认报告生成成功
- [ ] **步骤3:** 配置每日收盘分析定时任务
- [ ] **步骤4:** 设置邮件接收地址
- [ ] **步骤5:** （可选）配置盘中高频监测
- [ ] **步骤6:** （可选）自定义股票列表和风险偏好

---

## 7. 获取帮助

如果您在配置过程中遇到任何问题，可以：

1. 查看系统日志和错误信息
2. 检查各个模块的独立运行情况
3. 向我提出具体的问题，我会为您提供针对性的解决方案

祝您使用愉快！📈

