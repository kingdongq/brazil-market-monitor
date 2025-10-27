> Mime-Version: 1.0
> Content-Type: multipart/related; boundary="==MANUS_MULTIPART_BOUNDARY=="

--==MANUS_MULTIPART_BOUNDARY==
Content-Type: text/markdown

# 巴西金融市场实时监测与投资建议系统 - 最终解决方案

## 1. 概述

您好！根据您的需求，我为您设计并实现了一套完整的自动化系统，用于实时监测巴西的股票市场，并结合人工智能模型提供投资建议。该系统深度整合了现有的MCP服务器（Notion、Asana、Gmail）与外部金融数据API，为您提供一个从数据获取、智能分析到通知提醒的端到端解决方案。

### 主要功能

- **自动化数据获取**：系统能自动从 **Yahoo Finance API** 获取巴西B3交易所的股票数据，包括实时价格、历史K线和公司基本面信息。
- **智能化分析与建议**：利用技术指标（如RSI, MA, MACD）和 **OpenAI (gemini-2.5-flash)** 的强大语言模型，对市场数据进行深度分析，生成包括市场整体趋势、个股评价和投资组合建议在内的专业报告。
- **无缝工作流集成**：
  - **Notion**：自动将生成的市场分析报告和投资建议保存到您的Notion知识库，便于归档和查阅。
  - **Gmail**：可配置将每日报告通过邮件发送给指定收件人，确保您能及时获取最新洞察。
  - **Asana**：系统框架已包含Asana集成模块，可根据需要扩展，用于自动创建投资决策任务和跟踪执行状态。
- **灵活的自动化调度**：您可以根据需求，配置系统以不同的频率运行，例如高频的盘中监测、每日收盘分析或每周市场回顾。

### 系统架构

系统采用模块化设计，确保了高内聚、低耦合和良好的可扩展性。核心数据流如下：

![系统架构图](cid:system_architecture.png)

*图1: 系统高阶架构图*

## 2. 系统使用指南

我已经将所有代码和文档打包到 `brazil_market_monitor` 目录中。您可以直接在终端环境中使用它。

### 2.1 手动运行

您可以随时手动触发一次完整的监测和分析流程。这对于即时获取市场快照非常有用。

打开终端，执行以下命令：

```bash
cd /home/ubuntu/brazil_market_monitor
python3 main_monitor.py
```

如果您希望在手动运行时将报告发送到您的邮箱，可以添加 `--email` 参数：

```bash
python3 main_monitor.py --email your.email@example.com
```

### 2.2 自动化调度

本系统的核心优势在于其自动化能力。您可以使用 `schedule` 工具来配置定时任务，让系统在您指定的时间自动运行。

#### 示例 1：每日收盘分析

在每个交易日收盘后（例如巴西时间18:00，即GMT-3），自动运行完整分析并发送邮件报告。

- **Cron表达式**: `0 0 21 * * 1-5` (对应GMT时间，巴西时间18:00为GMT 21:00)
- **任务名称**: `Daily Brazil Market Report`
- **执行命令**: `cd /home/ubuntu/brazil_market_monitor && python3 main_monitor.py --email your.email@example.com`

您可以使用以下命令进行配置：

```python
default_api.schedule(
    brief="配置每日巴西市场收盘分析任务",
    type="cron",
    repeat=True,
    name="Daily Brazil Market Report",
    cron="0 0 21 * * 1-5",
    prompt="执行每日巴西市场收盘分析，并将报告发送到 your.email@example.com"
)
```

#### 示例 2：盘中高频监测

在交易时段内，每15分钟获取一次最新数据，用于价格预警或高频交易策略。

- **间隔**: `900` 秒 (15分钟)
- **任务名称**: `Intraday Brazil Market Fetch`
- **执行命令**: `cd /home/ubuntu/brazil_market_monitor && python3 fetch_stock_data.py`


### 2.3 查看产出

系统运行后，会生成以下产出：

- **数据文件**：存储在 `/home/ubuntu/brazil_market_monitor/data/` 目录下，包含最新的股票和指数数据 (`.json` 格式)。
- **分析报告**：存储在 `/home/ubuntu/brazil_market_monitor/reports/` 目录下，包含详细的市场分析和投资建议 (`.md` 和 `.json` 格式)。
- **Notion页面**：如果配置了Notion集成，报告会自动创建为Notion中的新页面。
- **电子邮件**：如果配置了邮件发送，您将在邮箱中收到格式化的报告。

## 3. 核心代码与模块说明

为了方便您理解和未来扩展，以下是核心脚本的简介：

| 文件名 | 主要功能 |
| :--- | :--- |
| `main_monitor.py` | **主协调脚本**。按顺序调用其他模块，完成数据获取、分析、建议生成和通知的完整流程。 |
| `fetch_stock_data.py` | **数据获取模块**。负责从Yahoo Finance API获取IBOVESPA指数和主要股票的行情数据。 |
| `technical_analysis.py` | **技术分析模块**。基于获取的K线数据，计算SMA, EMA, RSI, MACD等常用技术指标，并初步生成交易信号。 |
| `investment_advisor.py` | **投资建议模块**。调用OpenAI API，将结构化的市场数据和技术分析结果转化为自然语言的专业投资分析报告和组合建议。 |
| `mcp_notion_integration.py` | **MCP集成模块**。封装了与Notion、Asana和Gmail服务器的交互逻辑，负责将结果推送到这些平台。 |
| `setup_automation.sh` | **自动化配置脚本**。提供了配置自动化任务的说明和示例命令。 |

## 4. 未来扩展方向

该系统具有良好的可扩展性，您可以基于现有框架进行功能增强：

- **集成基金数据**：激活ANBIMA API的调用逻辑，将巴西本土基金纳入监测和分析范围。
- **高级风险管理**：引入更复杂的风险模型，如夏普比率、最大回撤计算，以评估投资组合的风险调整后收益。
- **个性化配置**：允许用户通过一个配置文件自定义关注的股票列表、风险偏好和通知规则。
- **可视化图表**：在报告中加入K线图、指标图等数据可视化图表，使分析结果更直观。

希望这套解决方案能帮助您更好地洞察巴西金融市场。如果您有任何问题或需要进一步的定制开发，请随时提出。

--==MANUS_MULTIPART_BOUNDARY==
Content-Type: image/png
Content-ID: <system_architecture.png>
Content-Location: /home/ubuntu/system_architecture.png

--==MANUS_MULTIPART_BOUNDARY==--

