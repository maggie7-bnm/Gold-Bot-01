"""
Mt5-Lab Professional Python Analysis Framework
Advanced backtesting and analysis for MetaTrader 5 systems
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import MetaTrader5 as mt5
from datetime import datetime, timedelta
import os

class Mt5LabAnalyzer:
    def __init__(self, mt5_path=None):
        """Initialize Mt5-Lab analyzer"""
        self.mt5_connected = False
        self.data_cache = {}
        
        # Initialize MT5 connection
        if not mt5.initialize(mt5_path):
            print("MT5 initialization failed")
        else:
            self.mt5_connected = True
            print("MT5 connected successfully")
    
    def get_market_data(self, symbol, timeframe, start_date, end_date):
        """Get historical market data from MT5"""
        if not self.mt5_connected:
            print("MT5 not connected")
            return None
        
        # Convert to MT5 timeframe
        tf_map = {
            'M1': mt5.TIMEFRAME_M1,
            'M5': mt5.TIMEFRAME_M5,
            'M15': mt5.TIMEFRAME_M15,
            'M30': mt5.TIMEFRAME_M30,
            'H1': mt5.TIMEFRAME_H1,
            'H4': mt5.TIMEFRAME_H4,
            'D1': mt5.TIMEFRAME_D1
        }
        
        tf = tf_map.get(timeframe, mt5.TIMEFRAME_H1)
        
        # Get rates
        rates = mt5.copy_rates_range(symbol, tf, start_date, end_date)
        
        if rates is not None:
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.set_index('time', inplace=True)
            return df
        
        return None
    
    def analyze_strategy_performance(self, trades_file):
        """Analyze strategy performance from trades file"""
        try:
            # Load trades data
            if trades_file.endswith('.csv'):
                trades = pd.read_csv(trades_file)
            else:
                print("Unsupported file format")
                return None
            
            # Basic performance metrics
            total_trades = len(trades)
            winning_trades = len(trades[trades['profit'] > 0])
            losing_trades = len(trades[trades['profit'] < 0])
            
            if total_trades == 0:
                print("No trades found")
                return None
            
            win_rate = winning_trades / total_trades * 100
            total_profit = trades['profit'].sum()
            avg_win = trades[trades['profit'] > 0]['profit'].mean() if winning_trades > 0 else 0
            avg_loss = trades[trades['profit'] < 0]['profit'].mean() if losing_trades > 0 else 0
            
            profit_factor = abs(avg_win * winning_trades / (avg_loss * losing_trades)) if losing_trades > 0 else float('inf')
            
            # Calculate drawdown
            trades['cumulative'] = trades['profit'].cumsum()
            trades['peak'] = trades['cumulative'].expanding().max()
            trades['drawdown'] = trades['cumulative'] - trades['peak']
            max_drawdown = trades['drawdown'].min()
            
            # Create performance report
            performance = {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': win_rate,
                'total_profit': total_profit,
                'average_win': avg_win,
                'average_loss': avg_loss,
                'profit_factor': profit_factor,
                'max_drawdown': max_drawdown
            }
            
            return performance, trades
            
        except Exception as e:
            print(f"Error analyzing trades: {e}")
            return None, None
    
    def plot_equity_curve(self, trades):
        """Plot equity curve from trades data"""
        if trades is None or len(trades) == 0:
            print("No trades data available")
            return
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Equity curve
        ax1.plot(trades.index, trades['cumulative'], linewidth=2, color='blue')
        ax1.fill_between(trades.index, trades['cumulative'], alpha=0.3, color='lightblue')
        ax1.set_title('Equity Curve', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Cumulative Profit')
        ax1.grid(True, alpha=0.3)
        
        # Drawdown
        ax2.fill_between(trades.index, trades['drawdown'], alpha=0.7, color='red')
        ax2.set_title('Drawdown', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Drawdown')
        ax2.set_xlabel('Trade Number')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('equity_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def optimize_parameters(self, symbol, strategy_func, param_ranges, start_date, end_date):
        """Optimize strategy parameters"""
        print("Starting parameter optimization...")
        
        best_result = None
        best_params = None
        best_fitness = -float('inf')
        
        # Get market data
        data = self.get_market_data(symbol, 'H1', start_date, end_date)
        if data is None:
            print("Failed to get market data")
            return None, None
        
        # Parameter combinations (simplified example)
        for param_set in self.generate_parameter_combinations(param_ranges):
            try:
                # Run strategy with parameters
                trades = strategy_func(data, param_set)
                
                if trades is not None and len(trades) > 0:
                    performance, _ = self.analyze_strategy_performance_from_trades(trades)
                    
                    if performance:
                        # Calculate fitness (example: profit factor * win rate)
                        fitness = performance['profit_factor'] * performance['win_rate']
                        
                        if fitness > best_fitness:
                            best_fitness = fitness
                            best_params = param_set
                            best_result = performance
                
            except Exception as e:
                print(f"Error testing parameters {param_set}: {e}")
                continue
        
        print(f"Optimization complete. Best fitness: {best_fitness}")
        return best_params, best_result
    
    def generate_parameter_combinations(self, param_ranges):
        """Generate parameter combinations for optimization"""
        # Simplified implementation - in practice, use more sophisticated methods
        combinations = []
        
        # Example: assuming param_ranges is {'fast_ma': range(5, 15), 'slow_ma': range(20, 30)}
        if 'fast_ma' in param_ranges and 'slow_ma' in param_ranges:
            for fast in param_ranges['fast_ma']:
                for slow in param_ranges['slow_ma']:
                    if fast < slow:  # Ensure fast < slow
                        combinations.append({'fast_ma': fast, 'slow_ma': slow})
        
        return combinations[:100]  # Limit combinations for demo
    
    def analyze_strategy_performance_from_trades(self, trades):
        """Analyze performance from trades list"""
        # Convert trades list to DataFrame
        df = pd.DataFrame(trades)
        if 'profit' not in df.columns:
            return None, None
        
        # Save temporary file and use existing function
        temp_file = 'temp_trades.csv'
        df.to_csv(temp_file, index=False)
        result = self.analyze_strategy_performance(temp_file)
        os.remove(temp_file)
        
        return result
    
    def generate_report(self, performance, trades, output_file="mt5lab_report.html"):
        """Generate comprehensive HTML report"""
        
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Mt5-Lab Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; text-align: center; }}
                .metric {{ background: #ecf0f1; padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; }}
                .positive {{ color: #27ae60; font-weight: bold; }}
                .negative {{ color: #e74c3c; font-weight: bold; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚀 Mt5-Lab Professional Analysis Report</h1>
                <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="metric">
                <h3>📊 Performance Summary</h3>
                <p><strong>Total Trades:</strong> {performance['total_trades']}</p>
                <p><strong>Win Rate:</strong> <span class="{'positive' if performance['win_rate'] > 50 else 'negative'}">{performance['win_rate']:.2f}%</span></p>
                <p><strong>Total Profit:</strong> <span class="{'positive' if performance['total_profit'] > 0 else 'negative'}">{performance['total_profit']:.2f}</span></p>
                <p><strong>Profit Factor:</strong> <span class="{'positive' if performance['profit_factor'] > 1 else 'negative'}">{performance['profit_factor']:.2f}</span></p>
                <p><strong>Max Drawdown:</strong> <span class="negative">{performance['max_drawdown']:.2f}</span></p>
            </div>
            
            <div class="metric">
                <h3>🎯 Recommendations</h3>
                <ul>
                    <li>{'Excellent' if performance['profit_factor'] > 2 else 'Good' if performance['profit_factor'] > 1.5 else 'Poor'} profit factor</li>
                    <li>{'Strong' if performance['win_rate'] > 60 else 'Moderate' if performance['win_rate'] > 40 else 'Weak'} win rate performance</li>
                    <li>{'Acceptable' if abs(performance['max_drawdown']) < 1000 else 'High'} drawdown risk</li>
                </ul>
            </div>
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html_template)
        
        print(f"Report generated: {output_file}")
    
    def __del__(self):
        """Cleanup MT5 connection"""
        if self.mt5_connected:
            mt5.shutdown()

# Example usage
if __name__ == "__main__":
    analyzer = Mt5LabAnalyzer()
    
    # Example: Analyze existing trades file
    print("Mt5-Lab Professional Python Analysis Framework")
    print("=" * 50)
    
    # This would analyze actual trades from your EA
    # performance, trades = analyzer.analyze_strategy_performance('trades.csv')
    # if performance:
    #     analyzer.plot_equity_curve(trades)
    #     analyzer.generate_report(performance, trades)
    
    print("Analysis framework ready for use!")
