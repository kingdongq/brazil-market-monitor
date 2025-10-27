#!/bin/bash
# 巴西金融市场监测系统 - 自动化配置脚本

echo "=================================================="
echo "巴西金融市场监测系统 - 自动化配置"
echo "=================================================="

# 设置工作目录
WORK_DIR="/home/ubuntu/brazil_market_monitor"
cd "$WORK_DIR"

echo ""
echo "当前工作目录: $WORK_DIR"
echo ""

# 显示可用的调度选项
echo "可用的自动化调度选项："
echo ""
echo "1. 实时监测（每15分钟）"
echo "   - 适用于交易时段的高频监测"
echo "   - 检测价格变动和触发警报"
echo ""
echo "2. 每日收盘分析（工作日 18:00）"
echo "   - 在B3交易所收盘后运行"
echo "   - 生成完整的日报"
echo "   - 发送邮件通知"
echo ""
echo "3. 每周总结（周五 19:00）"
echo "   - 生成周度市场回顾"
echo "   - 投资组合表现分析"
echo ""
echo "4. 手动运行"
echo "   - 立即执行一次完整的监测周期"
echo ""

# 提供示例命令
echo "=================================================="
echo "示例命令："
echo "=================================================="
echo ""
echo "# 手动运行（不发送邮件）"
echo "python3 $WORK_DIR/main_monitor.py"
echo ""
echo "# 手动运行（发送邮件）"
echo "python3 $WORK_DIR/main_monitor.py --email your@email.com"
echo ""
echo "# 仅获取数据"
echo "python3 $WORK_DIR/fetch_stock_data.py"
echo ""
echo "# 仅技术分析"
echo "python3 $WORK_DIR/technical_analysis.py"
echo ""
echo "# 仅生成投资建议"
echo "python3 $WORK_DIR/investment_advisor.py"
echo ""

# 创建快捷脚本
echo "=================================================="
echo "创建快捷脚本..."
echo "=================================================="

# 创建每日监测脚本
cat > "$WORK_DIR/run_daily_monitor.sh" << 'EOF'
#!/bin/bash
# 每日监测脚本
cd /home/ubuntu/brazil_market_monitor
python3 main_monitor.py --email ${RECIPIENT_EMAIL:-""}
EOF

chmod +x "$WORK_DIR/run_daily_monitor.sh"
echo "✓ 创建: run_daily_monitor.sh"

# 创建快速数据获取脚本
cat > "$WORK_DIR/run_quick_fetch.sh" << 'EOF'
#!/bin/bash
# 快速数据获取脚本
cd /home/ubuntu/brazil_market_monitor
python3 fetch_stock_data.py
EOF

chmod +x "$WORK_DIR/run_quick_fetch.sh"
echo "✓ 创建: run_quick_fetch.sh"

echo ""
echo "=================================================="
echo "配置完成！"
echo "=================================================="
echo ""
echo "使用Manus的schedule工具配置自动化："
echo ""
echo "示例1: 每日收盘后运行（巴西时间18:00 = GMT-3）"
echo '  时间: 18:00 (巴西时间)'
echo '  Cron: 0 0 18 * * 1-5'
echo '  命令: cd /home/ubuntu/brazil_market_monitor && python3 main_monitor.py'
echo ""
echo "示例2: 每15分钟快速监测"
echo '  间隔: 900秒 (15分钟)'
echo '  命令: cd /home/ubuntu/brazil_market_monitor && python3 fetch_stock_data.py'
echo ""
echo "注意: 请根据实际需求调整时区和执行频率"
echo ""

