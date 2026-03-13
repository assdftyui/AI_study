#!/usr/bin/env python3
"""
演示示例 - 单只股票深度分析
"""

import sys
sys.path.append('..')

from main import StockAnalyzer

def demo_single_stock():
    """演示单只股票分析"""
    analyzer = StockAnalyzer()
    
    # 分析 Tesla
    print("=" * 70)
    print("🔍 Tesla (TSLA) 深度分析")
    print("=" * 70)
    
    result = analyzer.analyze_stock('TSLA')
    
    if result:
        print(f"\n📊 基本信息:")
        print(f"  股票代码: {result['symbol']}")
        print(f"  公司名称: {result['name']}")
        print(f"  所属行业: {result['sector']}")
        print(f"  当前价格: ${result['current_price']}")
        print(f"  日涨跌: {result['daily_change_pct']:+.2f}%")
        
        print(f"\n📈 技术指标:")
        for indicator, value in result['indicators'].items():
            print(f"  {indicator}: {value}")
        
        print(f"\n🎯 策略信号:")
        for strategy, signal in result['strategies'].items():
            print(f"  {strategy}: {signal}")
        
        print(f"\n✅ 综合评级: {result['overall']['rating']} (置信度: {result['overall']['confidence']})")
    else:
        print("❌ 分析失败")

if __name__ == '__main__':
    demo_single_stock()
