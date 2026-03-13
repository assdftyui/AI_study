#!/usr/bin/env python3
"""
Quant Trading System - Main Stock Analyzer
量化交易系统 - 股票分析器

Features:
- Multi-strategy analysis (Trend Following, Mean Reversion, Momentum, Swing Trading)
- Technical indicators (MA, RSI, MACD, Bollinger Bands, ATR)
- Real-time data from Yahoo Finance
- Signal generation and backtesting
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

class TechnicalAnalysis:
    """技术分析指标计算"""
    
    @staticmethod
    def calculate_ma(data, periods=[5, 10, 20, 50, 200]):
        """计算移动平均线"""
        for period in periods:
            data[f'MA{period}'] = data['Close'].rolling(window=period).mean()
        return data
    
    @staticmethod
    def calculate_rsi(data, period=14):
        """计算RSI指标"""
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        return data
    
    @staticmethod
    def calculate_macd(data, fast=12, slow=26, signal=9):
        """计算MACD指标"""
        ema_fast = data['Close'].ewm(span=fast).mean()
        ema_slow = data['Close'].ewm(span=slow).mean()
        data['MACD'] = ema_fast - ema_slow
        data['MACD_Signal'] = data['MACD'].ewm(span=signal).mean()
        data['MACD_Hist'] = data['MACD'] - data['MACD_Signal']
        return data
    
    @staticmethod
    def calculate_bollinger(data, period=20, std_dev=2):
        """计算布林带"""
        data['BB_Middle'] = data['Close'].rolling(window=period).mean()
        data['BB_Std'] = data['Close'].rolling(window=period).std()
        data['BB_Upper'] = data['BB_Middle'] + (data['BB_Std'] * std_dev)
        data['BB_Lower'] = data['BB_Middle'] - (data['BB_Std'] * std_dev)
        data['BB_Position'] = (data['Close'] - data['BB_Lower']) / (data['BB_Upper'] - data['BB_Lower'])
        return data
    
    @staticmethod
    def calculate_atr(data, period=14):
        """计算ATR指标"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        data['ATR'] = true_range.rolling(period).mean()
        return data


class TradingStrategies:
    """交易策略集合"""
    
    @staticmethod
    def trend_following(data):
        """
        趋势跟踪策略 (Trend Following)
        - 金叉买入 (MA20 上穿 MA50)
        - 死叉卖出 (MA20 下穿 MA50)
        """
        latest = data.iloc[-1]
        prev = data.iloc[-5]
        
        golden_cross = (latest['MA20'] > latest['MA50']) and (prev['MA20'] <= prev['MA50'])
        death_cross = (latest['MA20'] < latest['MA50']) and (prev['MA20'] >= prev['MA50'])
        
        if golden_cross:
            return {'signal': 'BUY', 'type': 'Golden Cross', 'strength': 'Strong'}
        elif death_cross:
            return {'signal': 'SELL', 'type': 'Death Cross', 'strength': 'Strong'}
        elif latest['MA20'] > latest['MA50']:
            return {'signal': 'HOLD', 'type': 'Uptrend', 'strength': 'Medium'}
        else:
            return {'signal': 'WAIT', 'type': 'Downtrend', 'strength': 'Weak'}
    
    @staticmethod
    def mean_reversion(data):
        """
        均值回归策略 (Mean Reversion)
        - RSI < 30 且价格接近布林带下轨 = 买入
        - RSI > 70 且价格接近布林带上轨 = 卖出
        """
        latest = data.iloc[-1]
        rsi = latest['RSI']
        bb_pos = latest['BB_Position']
        
        if rsi < 30 and bb_pos < 0.2:
            return {'signal': 'BUY', 'type': 'Oversold', 'rsi': round(rsi, 1), 'strength': 'Strong'}
        elif rsi > 70 and bb_pos > 0.8:
            return {'signal': 'SELL', 'type': 'Overbought', 'rsi': round(rsi, 1), 'strength': 'Strong'}
        elif rsi < 40:
            return {'signal': 'WATCH_BUY', 'type': 'Near Oversold', 'rsi': round(rsi, 1), 'strength': 'Medium'}
        elif rsi > 60:
            return {'signal': 'WATCH_SELL', 'type': 'Near Overbought', 'rsi': round(rsi, 1), 'strength': 'Medium'}
        else:
            return {'signal': 'NEUTRAL', 'type': 'Normal', 'rsi': round(rsi, 1), 'strength': 'Weak'}
    
    @staticmethod
    def momentum(data):
        """
        动量策略 (Momentum)
        - 价格动量 + 成交量放大 = 买入
        - MACD 确认趋势
        """
        latest = data.iloc[-1]
        
        # 计算20日价格动量
        momentum = (data['Close'].iloc[-1] - data['Close'].iloc[-20]) / data['Close'].iloc[-20] * 100
        
        # 成交量比率
        vol_avg = data['Volume'].iloc[-20:].mean()
        vol_ratio = data['Volume'].iloc[-1] / vol_avg if vol_avg > 0 else 1
        
        # MACD信号
        macd_bullish = latest['MACD'] > latest['MACD_Signal']
        
        score = 0
        if momentum > 5: score += 2
        elif momentum > 2: score += 1
        elif momentum < -5: score -= 2
        
        if vol_ratio > 1.5: score += 1
        if macd_bullish: score += 1
        
        if score >= 3:
            return {'signal': 'STRONG_BUY', 'momentum': round(momentum, 2), 'volume_ratio': round(vol_ratio, 2)}
        elif score >= 2:
            return {'signal': 'BUY', 'momentum': round(momentum, 2), 'volume_ratio': round(vol_ratio, 2)}
        elif score <= -2:
            return {'signal': 'SELL', 'momentum': round(momentum, 2), 'volume_ratio': round(vol_ratio, 2)}
        else:
            return {'signal': 'HOLD', 'momentum': round(momentum, 2), 'volume_ratio': round(vol_ratio, 2)}
    
    @staticmethod
    def swing_trading(data):
        """
        波段交易策略 (Swing Trading)
        - 趋势向上 + 回调买入
        - ATR计算止损/止盈
        """
        latest = data.iloc[-1]
        
        # 趋势判断
        in_uptrend = latest['Close'] > latest['MA20'] > latest['MA50']
        pullback = latest['RSI'] < 50 and latest['RSI'] > 30
        
        if in_uptrend and pullback:
            stop_loss = latest['Close'] - 2 * latest['ATR']
            take_profit = latest['Close'] + 4 * latest['ATR']
            return {
                'signal': 'SWING_BUY',
                'entry': round(latest['Close'], 2),
                'stop_loss': round(stop_loss, 2),
                'take_profit': round(take_profit, 2),
                'risk_reward': '1:2'
            }
        return {'signal': 'NO_SETUP'}


class StockAnalyzer:
    """股票分析器主类"""
    
    def __init__(self):
        self.ta = TechnicalAnalysis()
        self.strategies = TradingStrategies()
        self.watchlist = [
            'NVDA', 'TSLA', 'AAPL', 'MSFT', 'AMD',
            'GOOGL', 'META', 'AMZN', 'NFLX', 'CRM',
            'BABA', 'TCEHY', 'PDD', 'NIO', 'LI'
        ]
    
    def fetch_data(self, symbol, period='6mo'):
        """获取股票数据"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            info = ticker.info
            return data, info
        except Exception as e:
            print(f"❌ 获取{symbol}失败: {e}")
            return None, None
    
    def analyze_stock(self, symbol):
        """完整分析一只股票"""
        data, info = self.fetch_data(symbol)
        if data is None or len(data) < 50:
            return None
        
        # 计算技术指标
        data = self.ta.calculate_ma(data)
        data = self.ta.calculate_rsi(data)
        data = self.ta.calculate_macd(data)
        data = self.ta.calculate_bollinger(data)
        data = self.ta.calculate_atr(data)
        
        # 获取最新数据
        latest = data.iloc[-1]
        prev = data.iloc[-2]
        daily_change = (latest['Close'] - prev['Close']) / prev['Close'] * 100
        
        # 运行所有策略
        analysis = {
            'symbol': symbol,
            'name': info.get('shortName', symbol),
            'sector': info.get('sector', 'N/A'),
            'current_price': round(latest['Close'], 2),
            'daily_change_pct': round(daily_change, 2),
            'volume': int(latest['Volume']),
            'market_cap': info.get('marketCap'),
            'pe_ratio': info.get('trailingPE'),
            'indicators': {
                'rsi': round(latest['RSI'], 2),
                'ma20': round(latest['MA20'], 2),
                'ma50': round(latest['MA50'], 2),
                'macd': round(latest['MACD'], 4),
                'bb_upper': round(latest['BB_Upper'], 2),
                'bb_lower': round(latest['BB_Lower'], 2),
                'atr': round(latest['ATR'], 2),
            },
            'strategies': {
                'trend_following': self.strategies.trend_following(data),
                'mean_reversion': self.strategies.mean_reversion(data),
                'momentum': self.strategies.momentum(data),
                'swing_trading': self.strategies.swing_trading(data),
            }
        }
        
        # 综合评分
        analysis['overall'] = self._calculate_overall(analysis['strategies'])
        
        return analysis
    
    def _calculate_overall(self, strategies):
        """计算综合信号"""
        buy_signals = 0
        sell_signals = 0
        
        for name, result in strategies.items():
            if result and 'signal' in result:
                sig = result['signal']
                if sig in ['BUY', 'STRONG_BUY', 'SWING_BUY']:
                    buy_signals += 1
                elif sig in ['SELL', 'STRONG_SELL']:
                    sell_signals += 1
        
        if buy_signals >= 2:
            return {'rating': 'BUY', 'confidence': buy_signals}
        elif sell_signals >= 2:
            return {'rating': 'SELL', 'confidence': sell_signals}
        else:
            return {'rating': 'HOLD', 'confidence': 0}
    
    def run_full_analysis(self, symbols=None):
        """运行完整分析"""
        if symbols is None:
            symbols = self.watchlist
        
        print("=" * 80)
        print("📊 QUANT TRADING SYSTEM - 量化股票分析系统")
        print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        print("\n正在分析以下策略:")
        print("  • Trend Following (趋势跟踪)")
        print("  • Mean Reversion (均值回归)")
        print("  • Momentum (动量策略)")
        print("  • Swing Trading (波段交易)")
        print("=" * 80)
        
        results = []
        for symbol in symbols:
            print(f"\n🔍 分析 {symbol}...", end=' ')
            result = self.analyze_stock(symbol)
            if result:
                results.append(result)
                print(f"✅ [{result['overall']['rating']}]")
            else:
                print("❌ 失败")
        
        # 输出汇总表
        self._print_summary(results)
        
        # 保存报告
        self._save_report(results)
        
        return results
    
    def _print_summary(self, results):
        """打印汇总表"""
        print("\n" + "=" * 80)
        print("📈 分析结果汇总")
        print("=" * 80)
        print(f"{'股票':<8} {'名称':<15} {'价格':<10} {'涨跌':<8} {'RSI':<6} {'信号':<10} {'置信度'}")
        print("-" * 80)
        
        for r in results:
            emoji = {
                'BUY': '🟢',
                'SELL': '🔴',
                'HOLD': '🟡'
            }.get(r['overall']['rating'], '⚪')
            
            print(f"{r['symbol']:<8} {r['name'][:14]:<15} "
                  f"${r['current_price']:<9.2f} {r['daily_change_pct']:+7.2f}% "
                  f"{r['indicators']['rsi']:>5.1f}   {emoji} {r['overall']['rating']:<6} "
                  f"{r['overall']['confidence']}")
    
    def _save_report(self, results):
        """保存详细报告"""
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n✅ 详细报告已保存: {filename}")


def main():
    """主函数"""
    analyzer = StockAnalyzer()
    
    # 分析所有观察列表中的股票
    results = analyzer.run_full_analysis()
    
    # 输出买入建议
    print("\n" + "=" * 80)
    print("🎯 今日买入建议")
    print("=" * 80)
    
    buy_recommendations = [r for r in results if r['overall']['rating'] == 'BUY']
    if buy_recommendations:
        for r in buy_recommendations:
            print(f"🟢 {r['symbol']} ({r['name']}) - ${r['current_price']}")
            for strategy, signal in r['strategies'].items():
                if 'BUY' in signal.get('signal', ''):
                    print(f"   • {strategy}: {signal['type']}")
    else:
        print("暂无强烈买入信号，建议观望")
    
    print("\n" + "=" * 80)
    print("⚠️  免责声明: 以上分析仅供参考，不构成投资建议")
    print("=" * 80)


if __name__ == '__main__':
    main()
