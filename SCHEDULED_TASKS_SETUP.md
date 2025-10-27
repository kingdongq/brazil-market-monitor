# 定时任务配置指南

**GitHub仓库**: https://github.com/kingdongq/brazil-market-monitor  
**配置时间**: 2025年10月26日  
**状态**: ✅ 测试通过

---

## 🎯 问题解决

### 原问题
定时任务创建新的沙盒环境时，找不到项目文件。

### 解决方案
将代码推送到GitHub，定时任务启动时自动克隆最新代码。

---

## 📦 GitHub仓库

### 仓库信息
- **名称**: brazil-market-monitor
- **地址**: https://github.com/kingdongq/brazil-market-monitor
- **可见性**: Public（公开）
- **描述**: 24小时自动化巴西股票和固定收益市场监控系统

### 包含内容
- ✅ 所有Python脚本（股票、固定收益、技术分析）
- ✅ 配置文档和使用指南
- ✅ README.md（完整的使用说明）
- ✅ .gitignore（保护敏感数据）
- ✅ 定时任务启动脚本

---

## 🚀 定时任务配置

### 任务1: 每周市场总结 ⭐⭐⭐⭐⭐

**时间**: 每周五 19:00（巴西时间）

**Cron表达式**: `0 0 22 * * 5`（UTC时间，对应巴西时间19:00）

**命令**:
```bash
cd /tmp && \
export TELEGRAM_BOT_TOKEN='8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M' && \
export TELEGRAM_CHAT_ID='7608044178' && \
gh repo clone kingdongq/brazil-market-monitor && \
cd brazil-market-monitor && \
bash run_scheduled_task.sh weekly
```

**功能**:
- 获取最新股票数据
- 生成技术分析
- 生成AI投资建议（189行完整报告）
- 发送到Telegram（摘要 + PDF）

---

### 任务2: 智能预警（可选）

**时间**: 每30分钟（交易日）

**Cron表达式**: `0 */30 13-20 * * 1-5`（UTC时间，对应巴西时间10:00-17:00）

**命令**:
```bash
cd /tmp && \
export TELEGRAM_BOT_TOKEN='8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M' && \
export TELEGRAM_CHAT_ID='7608044178' && \
gh repo clone kingdongq/brazil-market-monitor && \
cd brazil-market-monitor && \
bash run_scheduled_task.sh alert
```

**功能**:
- 检测市场异常波动
- 仅在触发条件时发送通知
- 节省积分

---

### 任务3: 每月固定收益报告（可选）

**时间**: 每月最后一个周五 19:00

**Cron表达式**: `0 0 22 23-31 * 5`（需要手动调整）

**命令**:
```bash
cd /tmp && \
export TELEGRAM_BOT_TOKEN='8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M' && \
export TELEGRAM_CHAT_ID='7608044178' && \
gh repo clone kingdongq/brazil-market-monitor && \
cd brazil-market-monitor && \
bash run_scheduled_task.sh fixed_income
```

**功能**:
- 更新Tesouro Direto收益率
- 更新固定收益周期阶段
- 生成投资建议

---

## 🔧 工作原理

### 执行流程

```
定时任务触发
    ↓
创建新的沙盒环境
    ↓
进入 /tmp 目录
    ↓
克隆GitHub仓库
    ↓
设置环境变量
    ↓
安装依赖（yfinance, pandas等）
    ↓
运行指定脚本
    ↓
生成报告
    ↓
发送到Telegram
    ↓
任务完成
```

### 优势

1. **无需持久化存储**
   - 每次都从GitHub获取最新代码
   - 不依赖沙盒文件系统

2. **易于更新**
   - 修改代码后推送到GitHub
   - 下次任务自动使用新代码

3. **环境隔离**
   - 每次运行都是全新环境
   - 避免状态污染

4. **可追溯**
   - Git历史记录所有变更
   - 可以回滚到任意版本

---

## 🔐 安全性

### 环境变量

Telegram凭证通过环境变量传递：
```bash
export TELEGRAM_BOT_TOKEN='...'
export TELEGRAM_CHAT_ID='...'
```

### Git忽略规则

敏感文件不会推送到GitHub：
- `data/*.json`（市场数据）
- `reports/*.pdf`（报告文件）
- `.env`（环境变量文件）
- `credentials.json`（凭证文件）

---

## 📊 测试结果

### 测试命令
```bash
cd /tmp && \
export TELEGRAM_BOT_TOKEN='8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M' && \
export TELEGRAM_CHAT_ID='7608044178' && \
gh repo clone kingdongq/brazil-market-monitor && \
cd brazil-market-monitor && \
bash run_scheduled_task.sh weekly
```

### 测试结果
```
✅ 代码克隆成功
✅ 依赖安装成功
✅ 数据获取成功
✅ 报告生成成功
✅ PDF转换成功
✅ Telegram发送成功
```

### 执行时间
约60-90秒（包括克隆、安装、运行）

---

## 💡 使用建议

### 推荐配置（中长期交易者）

**只配置1个任务**: 每周市场总结

**理由**:
- 信息量充足（189行完整分析）
- 避免信息过载
- 节省积分
- 符合中长期投资节奏

### 可选配置（需要实时监控）

**配置2个任务**: 每周总结 + 智能预警

**理由**:
- 周度深度分析
- 异常情况及时通知
- 平衡信息量和及时性

---

## 🔄 更新代码

### 如何更新

1. **在原任务中修改代码**
   ```bash
   cd /home/ubuntu/brazil_market_monitor
   # 修改文件...
   git add .
   git commit -m "Update: ..."
   git push
   ```

2. **下次定时任务自动使用新代码**
   - 无需重新配置
   - 自动克隆最新版本

### 示例：添加新股票

1. 编辑 `fetch_stock_data.py`
2. 添加新的股票代码
3. 提交并推送
4. 下次任务自动监控新股票

---

## 📅 Cron时间对照表

### 巴西时间 → UTC时间

| 巴西时间 | UTC时间 | Cron表达式 |
|---------|--------|-----------|
| 09:30 | 12:30 | `0 30 12 * * 1-5` |
| 10:00 | 13:00 | `0 0 13 * * 1-5` |
| 18:30 | 21:30 | `0 30 21 * * 1-5` |
| 19:00 | 22:00 | `0 0 22 * * 5` |

**注意**: 巴西时间 = UTC - 3小时

---

## ⚠️ 注意事项

### 1. GitHub访问

确保Manus能够访问GitHub：
- ✅ 已配置GitHub集成
- ✅ 使用 `gh` CLI工具
- ✅ 仓库为公开（无需认证）

### 2. 依赖安装

每次任务都会重新安装依赖：
- 使用 `pip3 install -q`（静默安装）
- 约需10-15秒
- 包含在总执行时间内

### 3. 积分消耗

每次任务消耗：
- 代码克隆：~500 tokens
- 依赖安装：~1,000 tokens
- 数据获取：~2,000 tokens
- AI分析：~15,000 tokens
- **总计**: ~18,000-20,000 tokens/次

**每周运行1次**: ~20,000 tokens/周 = ~80,000 tokens/月

### 4. 执行时间

总执行时间：60-90秒
- 克隆代码：5-10秒
- 安装依赖：10-15秒
- 数据获取：10-15秒
- AI分析：30-40秒
- 发送通知：5-10秒

---

## 🎯 下一步

### 立即配置

1. **在Manus中创建定时任务**
   - 任务名称：`巴西市场每周总结`
   - 时间：每周五 19:00（巴西时间）
   - 命令：复制上面的命令

2. **测试运行**
   - 手动触发一次
   - 确认Telegram收到报告

3. **等待自动运行**
   - 下周五19:00自动执行
   - 无需人工干预

### 可选优化

1. **添加固定收益监控**
   - 每月更新一次
   - 跟踪Selic利率变化

2. **自定义股票列表**
   - 修改 `fetch_stock_data.py`
   - 添加您关注的股票

3. **调整报告内容**
   - 修改 `generate_weekly_summary.py`
   - 自定义分析维度

---

## 📞 故障排查

### 问题1: 任务执行失败

**检查**:
- GitHub仓库是否可访问
- 环境变量是否正确
- Telegram Bot Token是否有效

**解决**:
```bash
# 手动测试
cd /tmp
gh repo clone kingdongq/brazil-market-monitor
cd brazil-market-monitor
bash run_scheduled_task.sh weekly
```

### 问题2: 未收到Telegram通知

**检查**:
- Bot Token是否正确
- Chat ID是否正确
- 是否给Bot发送过消息

**解决**:
```bash
# 测试Telegram连接
python3 -c "
import requests
bot_token = '8210154669:AAEMverG2CpAhVuIWdqnKJ0N2nMVOnW-24M'
chat_id = '7608044178'
url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
requests.post(url, json={'chat_id': chat_id, 'text': '测试消息'})
"
```

### 问题3: 依赖安装失败

**检查**:
- 网络连接
- PyPI是否可访问

**解决**:
```bash
# 手动安装
pip3 install yfinance pandas numpy requests pytz
```

---

## 🎊 总结

您现在拥有：

- ✅ **GitHub仓库**（代码持久化）
- ✅ **自动化定时任务**（无需人工干预）
- ✅ **Telegram通知**（即时推送）
- ✅ **完整的投资分析**（股票 + 固定收益）
- ✅ **投资大师智慧**（Peter Lynch + Buffett + Eker）

**从现在开始**:
- 每周五19:00自动收到市场分析
- 无需登录Manus
- 无需手动运行
- 只需查看Telegram

**祝您投资顺利！** 📈💰

---

*配置完成时间: 2025年10月26日 23:45*  
*GitHub仓库: https://github.com/kingdongq/brazil-market-monitor*

