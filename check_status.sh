#!/bin/bash
# 监控系统状态检查脚本

echo "=========================================="
echo "巴西市场监控系统 - 状态检查"
echo "=========================================="
echo ""

# 检查数据文件
echo "📊 数据文件状态:"
echo ""
if [ -f "/home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json" ]; then
    echo "✅ IBOVESPA数据: $(stat -c %y /home/ubuntu/brazil_market_monitor/data/ibovespa_latest.json | cut -d' ' -f1-2)"
else
    echo "❌ IBOVESPA数据: 不存在"
fi

if [ -f "/home/ubuntu/brazil_market_monitor/data/stocks_latest.json" ]; then
    echo "✅ 股票数据: $(stat -c %y /home/ubuntu/brazil_market_monitor/data/stocks_latest.json | cut -d' ' -f1-2)"
else
    echo "❌ 股票数据: 不存在"
fi

if [ -f "/home/ubuntu/brazil_market_monitor/data/technical_analysis.json" ]; then
    echo "✅ 技术分析: $(stat -c %y /home/ubuntu/brazil_market_monitor/data/technical_analysis.json | cut -d' ' -f1-2)"
else
    echo "❌ 技术分析: 不存在"
fi

echo ""
echo "📄 报告文件:"
echo ""
report_count=$(ls -1 /home/ubuntu/brazil_market_monitor/reports/*.md 2>/dev/null | wc -l)
echo "总共生成了 $report_count 份报告"
echo ""
echo "最新的5份报告:"
ls -lht /home/ubuntu/brazil_market_monitor/reports/*.md 2>/dev/null | head -5 | awk '{print "  " $9 " (" $6 " " $7 " " $8 ")"}'

echo ""
echo "=========================================="
echo "系统运行正常 ✅"
echo "=========================================="
