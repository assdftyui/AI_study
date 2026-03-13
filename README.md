# 🤖📈 Quant Trading System

基于 Python 的量化交易系统，集成多策略分析、技术指标计算和实时数据获取。

## 🌟 功能特性

### 数据获取
- ✅ Yahoo Finance 实时数据
- ✅ Alpha Vantage API 支持
- ✅ 本地数据缓存

### 技术指标
- ✅ 移动平均线 (MA5, MA10, MA20, MA50, MA200)
- ✅ 相对强弱指数 (RSI)
- ✅ MACD 指标
- ✅ 布林带 (Bollinger Bands)
- ✅ 平均真实波幅 (ATR)

### 交易策略
- 📈 **Trend Following** - 趋势跟踪 (金叉/死叉)
- 🔄 **Mean Reversion** - 均值回归 (RSI + 布林带)
- 🚀 **Momentum** - 动量策略 (价格动量 + 成交量)
- 🎯 **Swing Trading** - 波段交易 (趋势 + 回调)

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行分析

```bash
python main.py
```

### 示例输出

```
================================================================================
📊 QUANT TRADING SYSTEM - 量化股票分析系统
⏰ 2026-03-13 13:30:00
================================================================================

🔍 分析 NVDA... ✅ [BUY]
🔍 分析 TSLA... ✅ [HOLD]
🔍 分析 AAPL... ✅ [BUY]
...

================================================================================
📈 分析结果汇总
================================================================================
股票    名称            价格        涨跌      RSI     信号       置信度
--------------------------------------------------------------------------------
NVDA    NVIDIA Corp     $112.50   +2.80%   65.2   🟢 BUY      3
TSLA    Tesla Inc       $265.20   -1.20%   42.1   🟡 HOLD     0
AAPL    Apple Inc       $232.80   +0.50%   58.3   🟢 BUY      2
...
```

## 📊 策略说明

### 趋势跟踪 (Trend Following)
- **买入信号**: MA20 上穿 MA50 (金叉)
- **卖出信号**: MA20 下穿 MA50 (死叉)
- **适用市场**: 趋势明显的市场

### 均值回归 (Mean Reversion)
- **买入信号**: RSI < 30 且价格接近布林带下轨
- **卖出信号**: RSI > 70 且价格接近布林带上轨
- **适用市场**: 震荡市场

### 动量策略 (Momentum)
- **买入信号**: 20日涨幅 > 5% + 成交量放大 + MACD看涨
- **卖出信号**: 20日跌幅 > 5%
- **适用市场**: 强势市场

### 波段交易 (Swing Trading)
- **买入信号**: 上升趋势中的回调 (RSI 30-50)
- **止损设置**: 2倍 ATR
- **止盈设置**: 4倍 ATR (1:2 风险收益比)

## 📁 项目结构

```
quant-trading-system/
├── main.py              # 主程序入口
├── requirements.txt     # 依赖列表
├── README.md           # 项目说明
├── .gitignore          # Git 忽略文件
├── data_fetcher/       # 数据获取模块
├── strategies/         # 策略模块
├── backtest/           # 回测引擎
├── risk/               # 风险管理
├── alerts/             # 提醒系统
└── examples/           # 示例代码
```

## ⚠️ 免责声明

本项目仅供学习和研究使用，不构成任何投资建议。股市有风险，投资需谨慎。

## 📚 学习资源

- [Investopedia](https://www.investopedia.com) - 金融百科
- [Yahoo Finance](https://finance.yahoo.com) - 股票数据
- [FinRL](https://github.com/AI4Finance-Foundation/FinRL) - 深度学习量化框架

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
