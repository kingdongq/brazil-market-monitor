#!/bin/bash
# 每日监测脚本
cd /home/ubuntu/brazil_market_monitor
python3 main_monitor.py --email ${RECIPIENT_EMAIL:-""}
