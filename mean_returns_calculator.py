"""
Historical Mean Returns Calculator and Visualizer

This tool downloads historical stock data and calculates annualized mean returns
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


class MeanReturnAnalyzer:
    """
    Analyze and visualize historical mean returns for a portfolio of stocks.
    """
    
    def __init__(self, tickers: List[str], years: int = 5):
        """
        Initialize the Mean Return Analyzer.
        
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
    
    def calculate_returns(self):
        """Calculate various return metrics."""
        if self.price_data is None:
            self.fetch_data()
        
        print("\n📊 Calculating returns...")
        
        # Calculate daily returns
        daily_returns = self.price_data.pct_change().dropna()
        
        # Calculate cumulative returns
        cumulative_returns = (1 + daily_returns).cumprod() - 1
        
        # Store returns data
        self.returns_data = {
            'daily': daily_returns,
            'cumulative': cumulative_returns
        }
        
        # Calculate statistics for each ticker
        stats = {}
        for ticker in self.tickers:
            daily_ret = daily_returns[ticker] if len(self.tickers) > 1 else daily_returns.squeeze()
            
            # Annualized mean return (geometric mean is more accurate)
            mean_daily = daily_ret.mean()
            annualized_arithmetic = mean_daily * 252
            annualized_geometric = (1 + mean_daily) ** 252 - 1
            
            # Total return over period
            total_return = (self.price_data[ticker].iloc[-1] / self.price_data[ticker].iloc[0] - 1) if len(self.tickers) > 1 else (self.price_data.iloc[-1] / self.price_data.iloc[0] - 1)
            
            # CAGR (Compound Annual Growth Rate)
            years_actual = len(daily_ret) / 252
            cagr = (1 + total_return) ** (1 / years_actual) - 1
            
            # Monthly and yearly returns
            monthly_returns = daily_ret.resample('M').apply(lambda x: (1 + x).prod() - 1)
            yearly_returns = daily_ret.resample('Y').apply(lambda x: (1 + x).prod() - 1)
            
            stats[ticker] = {
                'mean_daily_return': mean_daily,
                'annualized_arithmetic_mean': annualized_arithmetic,
                'annualized_geometric_mean': annualized_geometric,
                'cagr': cagr,
                'total_return': total_return,
                'best_day': daily_ret.max(),
                'worst_day': daily_ret.min(),
                'positive_days_pct': (daily_ret > 0).sum() / len(daily_ret) * 100,
                'monthly_returns': monthly_returns,
                'yearly_returns': yearly_returns
            }
        
        self.statistics = stats
        print("✓ Returns calculated successfully")
        
    def print_summary(self):
        """Print summary statistics."""
        if self.statistics is None:
            self.calculate_returns()
        
        print("\n" + "="*80)
        print("HISTORICAL MEAN RETURNS ANALYSIS".center(80))
        print("="*80)
        
        for ticker in self.tickers:
            stats = self.statistics[ticker]
            
            print(f"\n📈 {ticker} - Mean Returns Summary:")
            print(f"  Period: {self.years} years")
            print(f"  Total Return: {stats['total_return']*100:,.2f}%")
            print(f"  CAGR (Compound Annual Growth Rate): {stats['cagr']*100:.2f}%")
            print(f"\n  Daily Statistics:")
            print(f"    Mean Daily Return: {stats['mean_daily_return']*100:.4f}%")
            print(f"    Best Day: {stats['best_day']*100:.2f}%")
            print(f"    Worst Day: {stats['worst_day']*100:.2f}%")
            print(f"    Positive Days: {stats['positive_days_pct']:.2f}%")
            print(f"\n  Annualized Returns:")
            print(f"    Arithmetic Mean: {stats['annualized_arithmetic_mean']*100:.2f}%")
            print(f"    Geometric Mean: {stats['annualized_geometric_mean']*100:.2f}%")
            print(f"\n  💡 Recommended for Monte Carlo: {stats['cagr']*100:.2f}% (CAGR)")
        
        print("\n" + "="*80)
    
    def visualize(self):
        """Create comprehensive visualizations of mean returns."""
        if self.statistics is None:
            self.calculate_returns()
        
        n_tickers = len(self.tickers)
        
        # Create figure with subplots
        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.35, wspace=0.3)
        
        # 1. Cumulative Returns Over Time
        ax1 = fig.add_subplot(gs[0, :])
        for ticker in self.tickers:
            cumulative = self.returns_data['cumulative'][ticker] if n_tickers > 1 else self.returns_data['cumulative']
            ax1.plot(cumulative.index, cumulative * 100, label=ticker, linewidth=2)
        
        ax1.set_xlabel('Date', fontsize=12)
        ax1.set_ylabel('Cumulative Return (%)', fontsize=12)
        ax1.set_title('Cumulative Returns Over Time', fontsize=14, fontweight='bold')
        ax1.legend(loc='best', fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.axhline(0, color='black', linestyle='--', linewidth=1)
        
        # 2. Distribution of Daily Returns
        ax2 = fig.add_subplot(gs[1, 0])
        for ticker in self.tickers:
            daily_ret = self.returns_data['daily'][ticker] if n_tickers > 1 else self.returns_data['daily']
            ax2.hist(daily_ret * 100, bins=50, alpha=0.6, label=ticker, edgecolor='black')
        
        ax2.set_xlabel('Daily Return (%)', fontsize=12)
        ax2.set_ylabel('Frequency', fontsize=12)
        ax2.set_title('Distribution of Daily Returns', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.axvline(0, color='red', linestyle='--', linewidth=1.5)
        
        # 3. Annualized Returns Comparison
        ax3 = fig.add_subplot(gs[1, 1])
        x_pos = np.arange(len(self.tickers))
        arithmetic_means = [self.statistics[t]['annualized_arithmetic_mean'] * 100 for t in self.tickers]
        geometric_means = [self.statistics[t]['annualized_geometric_mean'] * 100 for t in self.tickers]
        cagrs = [self.statistics[t]['cagr'] * 100 for t in self.tickers]
        
        width = 0.25
        ax3.bar(x_pos - width, arithmetic_means, width, label='Arithmetic Mean', alpha=0.8, color='skyblue')
        ax3.bar(x_pos, geometric_means, width, label='Geometric Mean', alpha=0.8, color='lightcoral')
        ax3.bar(x_pos + width, cagrs, width, label='CAGR', alpha=0.8, color='lightgreen')
        
        ax3.set_xlabel('Ticker', fontsize=12)
        ax3.set_ylabel('Annualized Return (%)', fontsize=12)
        ax3.set_title('Annualized Returns Comparison', fontsize=12, fontweight='bold')
        ax3.set_xticks(x_pos)
        ax3.set_xticklabels(self.tickers)
        ax3.legend(fontsize=10)
        ax3.grid(True, alpha=0.3, axis='y')
        ax3.axhline(0, color='black', linestyle='-', linewidth=0.5)
        
        # 4. Monthly Returns Heatmap (for first ticker if multiple)
        ax4 = fig.add_subplot(gs[1, 2])
        ticker = self.tickers[0]
        monthly_ret = self.statistics[ticker]['monthly_returns']
        
        # Prepare data for heatmap
        monthly_pivot = monthly_ret.to_frame('return')
        monthly_pivot['year'] = monthly_pivot.index.year
        monthly_pivot['month'] = monthly_pivot.index.month
        heatmap_data = monthly_pivot.pivot(index='year', columns='month', values='return') * 100
        
        sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='RdYlGn', center=0, 
                   cbar_kws={'label': 'Return (%)'}, ax=ax4, linewidths=0.5)
        ax4.set_xlabel('Month', fontsize=12)
        ax4.set_ylabel('Year', fontsize=12)
        ax4.set_title(f'{ticker} - Monthly Returns Heatmap', fontsize=12, fontweight='bold')
        
        # 5. Yearly Returns Bar Chart
        ax5 = fig.add_subplot(gs[2, :2])
        
        for i, ticker in enumerate(self.tickers):
            yearly_ret = self.statistics[ticker]['yearly_returns']
            years = yearly_ret.index.year
            x_pos = np.arange(len(years)) + i * 0.8 / n_tickers
            
            colors = ['green' if x > 0 else 'red' for x in yearly_ret.values]
            ax5.bar(x_pos, yearly_ret.values * 100, width=0.8/n_tickers, 
                   label=ticker, alpha=0.7)
        
        ax5.set_xlabel('Year', fontsize=12)
        ax5.set_ylabel('Annual Return (%)', fontsize=12)
        ax5.set_title('Yearly Returns', fontsize=12, fontweight='bold')
        ax5.set_xticks(np.arange(len(years)) + 0.4)
        ax5.set_xticklabels(years)
        ax5.legend(loc='best', fontsize=10)
        ax5.grid(True, alpha=0.3, axis='y')
        ax5.axhline(0, color='black', linestyle='-', linewidth=1)
        
        # 6. Rolling Mean Returns
        ax6 = fig.add_subplot(gs[2, 2])
        
        for ticker in self.tickers:
            daily_ret = self.returns_data['daily'][ticker] if n_tickers > 1 else self.returns_data['daily']
            rolling_mean = daily_ret.rolling(window=252).mean() * 252 * 100  # 1-year rolling
            ax6.plot(rolling_mean.index, rolling_mean, label=f'{ticker} (1Y Rolling)', linewidth=2)
        
        ax6.set_xlabel('Date', fontsize=12)
        ax6.set_ylabel('Annualized Return (%)', fontsize=12)
        ax6.set_title('Rolling 1-Year Annualized Returns', fontsize=12, fontweight='bold')
        ax6.legend(loc='best', fontsize=10)
        ax6.grid(True, alpha=0.3)
        ax6.axhline(0, color='red', linestyle='--', linewidth=1)
        
        plt.suptitle(f'Historical Mean Returns Analysis - {self.years} Year Period', 
                    fontsize=16, fontweight='bold', y=0.995)
        
        return fig


def main():
    """Run example analysis."""
    # Example with multiple tech stocks
    print("\n" + "🔍 MEAN RETURNS ANALYSIS" + "\n")
    
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'B']
    years = 5
    
    analyzer = MeanReturnAnalyzer(tickers=tickers, years=years)
    analyzer.fetch_data()
    analyzer.calculate_returns()
    analyzer.print_summary()
    
    fig = analyzer.visualize()
    plt.savefig('mean_returns_analysis.png', dpi=150, bbox_inches='tight')
    print("\n✓ Visualization saved to 'mean_returns_analysis.png'")
    plt.show()


if __name__ == "__main__":
    main()