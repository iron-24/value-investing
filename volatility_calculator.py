"""
Historical Volatility Calculator and Visualizer

This tool downloads historical stock data and calculates various volatility metrics
with comprehensive visualizations.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from typing import List, Dict

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)


class VolatilityAnalyzer:
    """
    Analyze and visualize historical volatility for a portfolio of stocks.
    """
    
    def __init__(self, tickers: List[str], years: int = 5):
        """
        Initialize the Volatility Analyzer.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock tickers to analyze
        years : int
            Number of years of historical data to analyze
        """
        self.tickers = tickers
        self.years = years
        self.price_data = None
        self.returns_data = None
        self.statistics = None
        
    def fetch_data(self):
        """Download historical price data."""
        print(f"📥 Fetching {self.years} years of historical data for {len(self.tickers)} ticker(s)...")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=self.years * 365)
        
        try:
            # Download data
            raw_data = yf.download(self.tickers, start=start_date, end=end_date, progress=False)
            
            # Handle different data structures based on number of tickers
            if len(self.tickers) == 1:
                # Single ticker: data comes as simple columns
                if 'Adj Close' in raw_data.columns:
                    data = raw_data['Adj Close'].to_frame()
                    data.columns = [self.tickers[0]]
                else:
                    data = raw_data['Close'].to_frame()
                    data.columns = [self.tickers[0]]
            else:
                # Multiple tickers: data has multi-level columns
                if 'Adj Close' in raw_data.columns.get_level_values(0):
                    data = raw_data['Adj Close']
                else:
                    data = raw_data['Close']
            
            self.price_data = data
            print(f"✓ Successfully downloaded data from {data.index[0].date()} to {data.index[-1].date()}")
            
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            raise
    
    def calculate_volatility(self):
        """Calculate various volatility metrics."""
        if self.price_data is None:
            self.fetch_data()
        
        print("\n📊 Calculating volatility metrics...")
        
        # Calculate daily returns
        daily_returns = self.price_data.pct_change().dropna()
        self.returns_data = daily_returns
        
        # Calculate statistics for each ticker
        stats = {}
        for ticker in self.tickers:
            daily_ret = daily_returns[ticker] if len(self.tickers) > 1 else daily_returns.squeeze()
            
            # Standard volatility measures
            daily_volatility = daily_ret.std()
            annualized_volatility = daily_volatility * np.sqrt(252)
            
            # Downside deviation (only negative returns)
            downside_returns = daily_ret[daily_ret < 0]
            downside_deviation = downside_returns.std() * np.sqrt(252)
            
            # Maximum drawdown
            cumulative = (1 + daily_ret).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            max_drawdown = drawdown.min()
            
            # Value at Risk (VaR) - 95% and 99% confidence
            var_95 = np.percentile(daily_ret, 5)
            var_99 = np.percentile(daily_ret, 1)
            
            # Conditional VaR (Expected Shortfall) - average of worst 5%
            cvar_95 = daily_ret[daily_ret <= var_95].mean()
            
            # Rolling volatilities
            rolling_30d = daily_ret.rolling(window=30).std() * np.sqrt(252)
            rolling_90d = daily_ret.rolling(window=90).std() * np.sqrt(252)
            rolling_252d = daily_ret.rolling(window=252).std() * np.sqrt(252)
            
            # Volatility of volatility (how volatile is volatility itself?)
            vol_of_vol = rolling_30d.std()
            
            # Intraday range-based volatility (Parkinson estimator if we had OHLC)
            # Using close-to-close as proxy
            
            # Coefficient of variation (volatility per unit of return)
            mean_return = daily_ret.mean() * 252
            cv = annualized_volatility / abs(mean_return) if mean_return != 0 else np.inf
            
            stats[ticker] = {
                'daily_volatility': daily_volatility,
                'annualized_volatility': annualized_volatility,
                'downside_deviation': downside_deviation,
                'max_drawdown': max_drawdown,
                'var_95': var_95,
                'var_99': var_99,
                'cvar_95': cvar_95,
                'rolling_30d': rolling_30d,
                'rolling_90d': rolling_90d,
                'rolling_252d': rolling_252d,
                'vol_of_vol': vol_of_vol,
                'coefficient_variation': cv,
                'drawdown_series': drawdown
            }
        
        self.statistics = stats
        print("✓ Volatility metrics calculated successfully")
        
    def print_summary(self):
        """Print summary statistics."""
        if self.statistics is None:
            self.calculate_volatility()
        
        print("\n" + "="*80)
        print("HISTORICAL VOLATILITY ANALYSIS".center(80))
        print("="*80)
        
        for ticker in self.tickers:
            stats = self.statistics[ticker]
            
            print(f"\n📉 {ticker} - Volatility Summary:")
            print(f"  Period: {self.years} years")
            print(f"\n  Standard Volatility:")
            print(f"    Daily Volatility: {stats['daily_volatility']*100:.4f}%")
            print(f"    Annualized Volatility: {stats['annualized_volatility']*100:.2f}%")
            print(f"    Downside Deviation: {stats['downside_deviation']*100:.2f}%")
            print(f"\n  Risk Metrics:")
            print(f"    Maximum Drawdown: {stats['max_drawdown']*100:.2f}%")
            print(f"    VaR (95%): {stats['var_95']*100:.2f}% (worst day in 20)")
            print(f"    VaR (99%): {stats['var_99']*100:.2f}% (worst day in 100)")
            print(f"    CVaR (95%): {stats['cvar_95']*100:.2f}% (average of worst 5%)")
            print(f"\n  Advanced Metrics:")
            print(f"    Volatility of Volatility: {stats['vol_of_vol']:.4f}")
            if stats['coefficient_variation'] != np.inf:
                print(f"    Coefficient of Variation: {stats['coefficient_variation']:.2f}")
            print(f"\n  💡 Recommended for Monte Carlo: {stats['annualized_volatility']*100:.2f}%")
        
        print("\n" + "="*80)
    
    def visualize(self):
        """Create comprehensive visualizations of volatility."""
        if self.statistics is None:
            self.calculate_volatility()
        
        n_tickers = len(self.tickers)
        
        # Create figure with subplots
        fig = plt.figure(figsize=(18, 14))
        gs = fig.add_gridspec(4, 3, hspace=0.4, wspace=0.3)
        
        # 1. Rolling Volatility Over Time
        ax1 = fig.add_subplot(gs[0, :])
        for ticker in self.tickers:
            rolling_vol = self.statistics[ticker]['rolling_30d']
            ax1.plot(rolling_vol.index, rolling_vol * 100, label=f'{ticker} (30-day)', linewidth=2, alpha=0.8)
        
        ax1.set_xlabel('Date', fontsize=12)
        ax1.set_ylabel('Annualized Volatility (%)', fontsize=12)
        ax1.set_title('Rolling 30-Day Volatility Over Time', fontsize=14, fontweight='bold')
        ax1.legend(loc='best', fontsize=10)
        ax1.grid(True, alpha=0.3)
        
        # 2. Volatility Comparison (30, 90, 252-day)
        ax2 = fig.add_subplot(gs[1, 0])
        for ticker in self.tickers:
            rolling_30 = self.statistics[ticker]['rolling_30d'].iloc[-1] * 100
            rolling_90 = self.statistics[ticker]['rolling_90d'].iloc[-1] * 100
            rolling_252 = self.statistics[ticker]['rolling_252d'].iloc[-1] * 100
            
            x_pos = self.tickers.index(ticker)
            ax2.bar(x_pos - 0.2, rolling_30, width=0.2, label='30-day' if x_pos == 0 else '', alpha=0.8, color='skyblue')
            ax2.bar(x_pos, rolling_90, width=0.2, label='90-day' if x_pos == 0 else '', alpha=0.8, color='lightcoral')
            ax2.bar(x_pos + 0.2, rolling_252, width=0.2, label='252-day' if x_pos == 0 else '', alpha=0.8, color='lightgreen')
        
        ax2.set_xlabel('Ticker', fontsize=12)
        ax2.set_ylabel('Annualized Volatility (%)', fontsize=12)
        ax2.set_title('Current Rolling Volatilities', fontsize=12, fontweight='bold')
        ax2.set_xticks(range(len(self.tickers)))
        ax2.set_xticklabels(self.tickers)
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 3. Distribution of Returns (to show volatility spread)
        ax3 = fig.add_subplot(gs[1, 1])
        for ticker in self.tickers:
            daily_ret = self.returns_data[ticker] if n_tickers > 1 else self.returns_data
            ax3.hist(daily_ret * 100, bins=60, alpha=0.5, label=ticker, density=True)
        
        ax3.set_xlabel('Daily Return (%)', fontsize=12)
        ax3.set_ylabel('Density', fontsize=12)
        ax3.set_title('Return Distribution (Volatility Spread)', fontsize=12, fontweight='bold')
        ax3.legend(loc='best', fontsize=10)
        ax3.grid(True, alpha=0.3, axis='y')
        ax3.axvline(0, color='red', linestyle='--', linewidth=1.5)
        
        # 4. Volatility Ranking
        ax4 = fig.add_subplot(gs[1, 2])
        volatilities = [self.statistics[t]['annualized_volatility'] * 100 for t in self.tickers]
        colors = plt.cm.RdYlGn_r(np.linspace(0.3, 0.8, len(self.tickers)))
        
        sorted_indices = np.argsort(volatilities)
        sorted_tickers = [self.tickers[i] for i in sorted_indices]
        sorted_vols = [volatilities[i] for i in sorted_indices]
        
        bars = ax4.barh(range(len(sorted_tickers)), sorted_vols, color=colors)
        ax4.set_yticks(range(len(sorted_tickers)))
        ax4.set_yticklabels(sorted_tickers)
        ax4.set_xlabel('Annualized Volatility (%)', fontsize=12)
        ax4.set_title('Volatility Ranking', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (ticker, vol) in enumerate(zip(sorted_tickers, sorted_vols)):
            ax4.text(vol + 1, i, f'{vol:.1f}%', va='center', fontsize=9)
        
        # 5. Drawdown Chart
        ax5 = fig.add_subplot(gs[2, :2])
        for ticker in self.tickers:
            drawdown = self.statistics[ticker]['drawdown_series']
            ax5.fill_between(drawdown.index, drawdown * 100, 0, alpha=0.5, label=ticker)
        
        ax5.set_xlabel('Date', fontsize=12)
        ax5.set_ylabel('Drawdown (%)', fontsize=12)
        ax5.set_title('Historical Drawdowns', fontsize=12, fontweight='bold')
        ax5.legend(loc='best', fontsize=10)
        ax5.grid(True, alpha=0.3)
        
        # 6. Max Drawdown Comparison
        ax6 = fig.add_subplot(gs[2, 2])
        max_drawdowns = [self.statistics[t]['max_drawdown'] * 100 for t in self.tickers]
        colors_dd = ['red' if x < -20 else 'orange' if x < -10 else 'yellow' for x in max_drawdowns]
        
        bars = ax6.bar(range(len(self.tickers)), max_drawdowns, color=colors_dd, alpha=0.7)
        ax6.set_xticks(range(len(self.tickers)))
        ax6.set_xticklabels(self.tickers)
        ax6.set_ylabel('Maximum Drawdown (%)', fontsize=12)
        ax6.set_title('Maximum Drawdowns', fontsize=12, fontweight='bold')
        ax6.grid(True, alpha=0.3, axis='y')
        ax6.axhline(-20, color='red', linestyle='--', alpha=0.5, linewidth=1)
        ax6.axhline(-10, color='orange', linestyle='--', alpha=0.5, linewidth=1)
        
        # Add value labels
        for i, (ticker, dd) in enumerate(zip(self.tickers, max_drawdowns)):
            ax6.text(i, dd - 2, f'{dd:.1f}%', ha='center', va='top', fontsize=9, fontweight='bold')
        
        # 7. VaR and CVaR Comparison
        ax7 = fig.add_subplot(gs[3, 0])
        x_pos = np.arange(len(self.tickers))
        var_95 = [self.statistics[t]['var_95'] * 100 for t in self.tickers]
        var_99 = [self.statistics[t]['var_99'] * 100 for t in self.tickers]
        cvar_95 = [self.statistics[t]['cvar_95'] * 100 for t in self.tickers]
        
        width = 0.25
        ax7.bar(x_pos - width, var_95, width, label='VaR 95%', alpha=0.8, color='orange')
        ax7.bar(x_pos, var_99, width, label='VaR 99%', alpha=0.8, color='red')
        ax7.bar(x_pos + width, cvar_95, width, label='CVaR 95%', alpha=0.8, color='darkred')
        
        ax7.set_xlabel('Ticker', fontsize=12)
        ax7.set_ylabel('Daily Loss (%)', fontsize=12)
        ax7.set_title('Value at Risk Metrics', fontsize=12, fontweight='bold')
        ax7.set_xticks(x_pos)
        ax7.set_xticklabels(self.tickers)
        ax7.legend(fontsize=10)
        ax7.grid(True, alpha=0.3, axis='y')
        
        # 8. Volatility Cone (first ticker)
        ax8 = fig.add_subplot(gs[3, 1])
        ticker = self.tickers[0]
        
        windows = [30, 60, 90, 180, 252]
        percentiles = [10, 25, 50, 75, 90]
        vol_data = []
        
        daily_ret = self.returns_data[ticker] if n_tickers > 1 else self.returns_data
        for window in windows:
            rolling_vol = daily_ret.rolling(window=window).std() * np.sqrt(252) * 100
            vol_data.append([np.percentile(rolling_vol.dropna(), p) for p in percentiles])
        
        vol_data = np.array(vol_data).T
        
        for i, p in enumerate(percentiles):
            ax8.plot(windows, vol_data[i], marker='o', label=f'{p}th percentile', linewidth=2)
        
        ax8.set_xlabel('Window (days)', fontsize=12)
        ax8.set_ylabel('Annualized Volatility (%)', fontsize=12)
        ax8.set_title(f'{ticker} - Volatility Cone', fontsize=12, fontweight='bold')
        ax8.legend(fontsize=9)
        ax8.grid(True, alpha=0.3)
        
        # 9. Downside vs Total Volatility
        ax9 = fig.add_subplot(gs[3, 2])
        total_vol = [self.statistics[t]['annualized_volatility'] * 100 for t in self.tickers]
        downside_vol = [self.statistics[t]['downside_deviation'] * 100 for t in self.tickers]
        
        ax9.scatter(total_vol, downside_vol, s=200, alpha=0.6, c=range(len(self.tickers)), cmap='viridis')
        
        for i, ticker in enumerate(self.tickers):
            ax9.annotate(ticker, (total_vol[i], downside_vol[i]), 
                        xytext=(5, 5), textcoords='offset points', fontsize=10, fontweight='bold')
        
        # Add diagonal line (where downside = total)
        max_val = max(max(total_vol), max(downside_vol))
        ax9.plot([0, max_val], [0, max_val], 'r--', alpha=0.5, linewidth=1)
        
        ax9.set_xlabel('Total Volatility (%)', fontsize=12)
        ax9.set_ylabel('Downside Deviation (%)', fontsize=12)
        ax9.set_title('Downside vs Total Volatility', fontsize=12, fontweight='bold')
        ax9.grid(True, alpha=0.3)
        
        plt.suptitle(f'Historical Volatility Analysis - {self.years} Year Period', 
                    fontsize=16, fontweight='bold', y=0.998)
        
        return fig


def main():
    """Run example analysis."""
    print("\n" + "⚡ VOLATILITY ANALYSIS" + "\n")
    
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'B']
    years = 5
    
    analyzer = VolatilityAnalyzer(tickers=tickers, years=years)
    analyzer.fetch_data()
    analyzer.calculate_volatility()
    analyzer.print_summary()
    
    fig = analyzer.visualize()
    plt.savefig('volatility_analysis.png', dpi=150, bbox_inches='tight')
    print("\n✓ Visualization saved to 'volatility_analysis.png'")
    plt.show()


if __name__ == "__main__":
    main()