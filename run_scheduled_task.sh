#!/bin/bash

# 巴西投资助手 - 定时任务启动脚本
# 用于Manus定时任务自动运行

set -e

echo "=========================================="
echo "巴西投资助手 - 定时任务启动"
echo "=========================================="
echo ""

# 1. 进入临时目录
cd /tmp

# 2. 克隆代码（如果已存在则删除）
if [ -d "brazil-market-monitor" ]; then
    echo "📁 删除旧代码..."
    rm -rf brazil-market-monitor
fi

echo "📥 克隆最新代码..."
gh repo clone kingdongq/brazil-market-monitor

# 3. 进入项目目录
cd brazil-market-monitor

# 4. 创建必要的目录
mkdir -p data reports

# 5. 设置环境变量
echo "🔧 配置环境变量..."
export TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M}"
export TELEGRAM_CHAT_ID="${TELEGRAM_CHAT_ID:-7608044178}"

# 6. 安装依赖
echo "📦 安装依赖..."
pip3 install -q yfinance pandas numpy requests pytz

# 7. 运行任务
echo ""
echo "=========================================="
echo "🚀 开始执行任务"
echo "=========================================="
echo ""

# 根据参数决定运行哪个任务
case "${1:-weekly}" in
    "weekly")
        echo "📊 运行每周总结..."
        python3 generate_weekly_summary.py
        ;;
    "daily")
        echo "📊 运行每日快报..."
        python3 generate_daily_brief.py
        ;;
    "fixed_income")
        echo "💰 运行固定收益分析..."
        python3 fetch_fixed_income_data.py
        python3 generate_fixed_income_report.py
        ;;
    "alert")
        echo "⚠️ 运行智能预警..."
        python3 smart_alert_monitor.py
        ;;
    *)
        echo "❌ 未知任务类型: $1"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "✅ 任务执行完成"
echo "=========================================="

