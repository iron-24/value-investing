"""
Monte Carlo Portfolio Simulator
A flexible tool for simulating portfolio performance over time with configurable
stocks, contribution schedules, and comprehensive visualizations.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import seaborn as sns
from typing import List, Dict, Tuple, Optional

# Set style for better looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)

# Default stock characteristics (annualized mean return and volatility)
DEFAULT_STOCK_PARAMS = {
    'NVDA': {'mean_return': 0.35, 'volatility': 0.45},    # High growth, high volatility
    'AAPL': {'mean_return': 0.25, 'volatility': 0.28},    # Large cap tech
    'MSFT': {'mean_return': 0.22, 'volatility': 0.25},    # Stable tech giant
    'GOOGL': {'mean_return': 0.20, 'volatility': 0.27},   # Large cap tech
    'AMZN': {'mean_return': 0.24, 'volatility': 0.32},    # E-commerce growth
    'TSLA': {'mean_return': 0.30, 'volatility': 0.55},    # High growth, very high volatility
    'SPY': {'mean_return': 0.10, 'volatility': 0.18},     # S&P 500 ETF
    'VOO': {'mean_return': 0.10, 'volatility': 0.18},     # S&P 500 ETF
    'VTI': {'mean_return': 0.10, 'volatility': 0.19},     # Total market ETF
    'QQQ': {'mean_return': 0.13, 'volatility': 0.22},     # NASDAQ ETF
    'DEFAULT': {'mean_return': 0.12, 'volatility': 0.20}  # Generic stock
}


class MonteCarloPortfolioSimulator:
    """
    Monte Carlo simulator for long-term investment portfolios.
    
    Features:
    - Configurable stock selection with automatic data fetching
    - Multiple contribution schedules (monthly, bi-weekly, yearly)
    - Comprehensive visualization suite
    - Statistical analysis of outcomes
    """
    
    def __init__(self, 
                 tickers: List[str],
                 allocations: List[float],
                 initial_investment: float = 10000,
                 contribution_amount: float = 500,
                 contribution_frequency: str = 'monthly',
                 years: int = 10,
                 num_simulations: int = 10000,
                 custom_stock_params: Optional[Dict] = None,
                 correlation: float = 0.5):
        """
        Initialize the Monte Carlo simulator.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock tickers (e.g., ['AAPL', 'MSFT', 'GOOGL'])
        allocations : List[float]
            Portfolio allocation for each ticker (must sum to 1.0)
        initial_investment : float
            Starting portfolio value
        contribution_amount : float
            Amount to contribute at each interval
        contribution_frequency : str
            'monthly', 'biweekly', or 'yearly'
        years : int
            Number of years to simulate
        num_simulations : int
            Number of Monte Carlo simulations to run
        custom_stock_params : Optional[Dict]
            Custom parameters for stocks not in default list
            Format: {'TICKER': {'mean_return': 0.15, 'volatility': 0.25}}
        correlation : float
            Correlation coefficient between stocks (default 0.5)
        """
        self.tickers = tickers
        self.allocations = np.array(allocations)
        self.initial_investment = initial_investment
        self.contribution_amount = contribution_amount
        self.contribution_frequency = contribution_frequency
        self.years = years
        self.num_simulations = num_simulations
        self.correlation = correlation
        
        # Merge custom params with defaults
        self.stock_params = DEFAULT_STOCK_PARAMS.copy()
        if custom_stock_params:
            self.stock_params.update(custom_stock_params)
        
        # Validate inputs
        if not np.isclose(sum(allocations), 1.0):
            raise ValueError("Allocations must sum to 1.0")
        if len(tickers) != len(allocations):
            raise ValueError("Number of tickers must match number of allocations")
        
        # Initialize data containers
        self.historical_data = None
        self.returns = None
        self.mean_returns = None
        self.cov_matrix = None
        self.simulation_results = None
        
    def generate_synthetic_data(self):
        """Generate synthetic historical price data based on stock parameters."""
        print(f"Generating synthetic historical data for simulation...")
        
        # Use stock parameters or defaults
        stock_data = []
        for ticker in self.tickers:
            params = self.stock_params.get(ticker, self.stock_params['DEFAULT'])
            stock_data.append({
                'ticker': ticker,
                'mean_return': params['mean_return'],
                'volatility': params['volatility']
            })
            print(f"  {ticker}: Mean Return = {params['mean_return']*100:.1f}%, Volatility = {params['volatility']*100:.1f}%")
        
        # Store the parameters
        self.stock_data = stock_data
        print(f"✓ Data prepared for {len(self.tickers)} ticker(s)")
    
    def calculate_returns_statistics(self):
        """Calculate mean returns and covariance matrix from stock parameters."""
        if not hasattr(self, 'stock_data'):
            self.generate_synthetic_data()
        
        # Determine the frequency multiplier
        if self.contribution_frequency == 'monthly':
            periods_per_year = 12
        elif self.contribution_frequency == 'biweekly':
            periods_per_year = 26
        elif self.contribution_frequency == 'yearly':
            periods_per_year = 1
        else:
            raise ValueError("Frequency must be 'monthly', 'biweekly', or 'yearly'")
        
        # Extract annualized parameters
        mean_returns = np.array([s['mean_return'] for s in self.stock_data])
        volatilities = np.array([s['volatility'] for s in self.stock_data])
        
        # Create covariance matrix with specified correlation
        n_stocks = len(self.tickers)
        correlation_matrix = np.full((n_stocks, n_stocks), self.correlation)
        np.fill_diagonal(correlation_matrix, 1.0)
        
        # Convert to covariance matrix
        cov_matrix = np.outer(volatilities, volatilities) * correlation_matrix
        
        # Convert to period-specific returns
        self.mean_returns = mean_returns
        self.volatilities = volatilities
        self.period_mean_returns = mean_returns / periods_per_year
        self.period_cov_matrix = cov_matrix / periods_per_year
        self.periods_per_year = periods_per_year
        
        print(f"\n📊 Portfolio Statistics (Annualized):")
        for i, ticker in enumerate(self.tickers):
            print(f"  {ticker}: Mean Return = {mean_returns[i]*100:.2f}%, Volatility = {volatilities[i]*100:.2f}%")
        print(f"  Stock Correlation: {self.correlation:.2f}")
    
    def run_simulation(self):
        """Run Monte Carlo simulation."""
        if self.mean_returns is None:
            self.calculate_returns_statistics()
        
        print(f"\n🎲 Running {self.num_simulations:,} Monte Carlo simulations...")
        
        # Calculate number of periods
        total_periods = self.years * self.periods_per_year
        
        # Initialize results array
        self.simulation_results = np.zeros((self.num_simulations, total_periods + 1))
        self.simulation_results[:, 0] = self.initial_investment
        
        # Run simulations
        for sim in range(self.num_simulations):
            portfolio_value = self.initial_investment
            
            for period in range(1, total_periods + 1):
                # Generate random returns for this period using multivariate normal distribution
                random_returns = np.random.multivariate_normal(
                    self.period_mean_returns, 
                    self.period_cov_matrix
                )
                
                # Calculate portfolio return based on allocations
                portfolio_return = np.dot(self.allocations, random_returns)
                
                # Update portfolio value
                portfolio_value = portfolio_value * (1 + portfolio_return) + self.contribution_amount
                
                self.simulation_results[sim, period] = portfolio_value
        
        print(f"✓ Simulations complete!")
        
    def calculate_statistics(self) -> Dict:
        """Calculate key statistics from simulation results."""
        if self.simulation_results is None:
            self.run_simulation()
        
        final_values = self.simulation_results[:, -1]
        
        total_contributed = self.initial_investment + (self.contribution_amount * self.years * self.periods_per_year)
        
        stats = {
            'median_final': np.median(final_values),
            'mean_final': np.mean(final_values),
            'percentile_10': np.percentile(final_values, 10),
            'percentile_25': np.percentile(final_values, 25),
            'percentile_75': np.percentile(final_values, 75),
            'percentile_90': np.percentile(final_values, 90),
            'min_final': np.min(final_values),
            'max_final': np.max(final_values),
            'std_final': np.std(final_values),
            'total_contributed': total_contributed,
            'median_gain': np.median(final_values) - total_contributed,
            'probability_profit': np.sum(final_values > total_contributed) / self.num_simulations * 100
        }
        
        return stats
    
    def plot_simulations(self, num_paths_to_plot: int = 100):
        """
        Create comprehensive visualization of simulation results.
        
        Parameters:
        -----------
        num_paths_to_plot : int
            Number of individual simulation paths to display
        """
        if self.simulation_results is None:
            self.run_simulation()
        
        # Create time axis
        if self.contribution_frequency == 'monthly':
            time_labels = np.arange(0, self.years + 1/12, 1/12)
        elif self.contribution_frequency == 'biweekly':
            time_labels = np.arange(0, self.years + 1/26, 1/26)
        else:  # yearly
            time_labels = np.arange(0, self.years + 1, 1)
        
        time_labels = time_labels[:self.simulation_results.shape[1]]
        
        # Create figure with subplots
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Simulation paths with percentiles
        ax1 = fig.add_subplot(gs[0, :])
        
        # Plot sample paths
        sample_indices = np.random.choice(self.num_simulations, num_paths_to_plot, replace=False)
        for idx in sample_indices:
            ax1.plot(time_labels, self.simulation_results[idx], alpha=0.1, color='blue', linewidth=0.5)
        
        # Plot percentiles
        percentiles = [10, 25, 50, 75, 90]
        colors = ['#d62728', '#ff7f0e', '#2ca02c', '#ff7f0e', '#d62728']
        labels = ['10th percentile', '25th percentile', 'Median', '75th percentile', '90th percentile']
        
        for p, color, label in zip(percentiles, colors, labels):
            values = np.percentile(self.simulation_results, p, axis=0)
            ax1.plot(time_labels, values, color=color, linewidth=2.5, label=label)
        
        ax1.set_xlabel('Years', fontsize=12)
        ax1.set_ylabel('Portfolio Value ($)', fontsize=12)
        ax1.set_title('Monte Carlo Simulation: Portfolio Growth Over Time', fontsize=14, fontweight='bold')
        ax1.legend(loc='upper left', fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        
        # 2. Final value distribution (histogram)
        ax2 = fig.add_subplot(gs[1, 0])
        final_values = self.simulation_results[:, -1]
        ax2.hist(final_values, bins=50, color='steelblue', alpha=0.7, edgecolor='black')
        ax2.axvline(np.median(final_values), color='green', linestyle='--', linewidth=2, label=f'Median: ${np.median(final_values):,.0f}')
        ax2.axvline(np.mean(final_values), color='orange', linestyle='--', linewidth=2, label=f'Mean: ${np.mean(final_values):,.0f}')
        ax2.set_xlabel('Final Portfolio Value ($)', fontsize=12)
        ax2.set_ylabel('Frequency', fontsize=12)
        ax2.set_title(f'Distribution of Final Values (Year {self.years})', fontsize=12, fontweight='bold')
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        
        # 3. Cumulative probability distribution
        ax3 = fig.add_subplot(gs[1, 1])
        sorted_values = np.sort(final_values)
        cumulative_prob = np.arange(1, len(sorted_values) + 1) / len(sorted_values) * 100
        ax3.plot(sorted_values, cumulative_prob, color='darkblue', linewidth=2)
        
        stats = self.calculate_statistics()
        for percentile in [10, 25, 50, 75, 90]:
            value = np.percentile(final_values, percentile)
            ax3.axhline(percentile, color='gray', linestyle=':', alpha=0.5)
            ax3.axvline(value, color='gray', linestyle=':', alpha=0.5)
            ax3.plot(value, percentile, 'ro', markersize=8)
            ax3.annotate(f'${value/1000:.0f}K', xy=(value, percentile), 
                        xytext=(10, 0), textcoords='offset points', fontsize=9)
        
        ax3.set_xlabel('Portfolio Value ($)', fontsize=12)
        ax3.set_ylabel('Probability (%)', fontsize=12)
        ax3.set_title('Cumulative Probability Distribution', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        
        # 4. Returns distribution over time
        ax4 = fig.add_subplot(gs[2, 0])
        
        # Calculate returns at different time points
        time_points = [int(self.years * self.periods_per_year * 0.25),
                      int(self.years * self.periods_per_year * 0.5),
                      int(self.years * self.periods_per_year * 0.75),
                      -1]
        time_labels_box = [f'{self.years*0.25:.1f}yr', f'{self.years*0.5:.1f}yr', 
                          f'{self.years*0.75:.1f}yr', f'{self.years}yr']
        
        returns_data = []
        for tp in time_points:
            invested = self.initial_investment + (self.contribution_amount * abs(tp))
            returns = ((self.simulation_results[:, tp] - invested) / invested) * 100
            returns_data.append(returns)
        
        bp = ax4.boxplot(returns_data, tick_labels=time_labels_box, patch_artist=True)
        for patch in bp['boxes']:
            patch.set_facecolor('lightblue')
        ax4.axhline(0, color='red', linestyle='--', alpha=0.5)
        ax4.set_xlabel('Time Period', fontsize=12)
        ax4.set_ylabel('Return (%)', fontsize=12)
        ax4.set_title('Distribution of Returns Over Time', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # 5. Summary statistics table
        ax5 = fig.add_subplot(gs[2, 1])
        ax5.axis('off')
        
        stats = self.calculate_statistics()
        
        table_data = [
            ['Metric', 'Value'],
            ['Initial Investment', f"${stats['total_contributed']:,.0f}"],
            ['', ''],
            ['Median Final Value', f"${stats['median_final']:,.0f}"],
            ['Mean Final Value', f"${stats['mean_final']:,.0f}"],
            ['', ''],
            ['10th Percentile', f"${stats['percentile_10']:,.0f}"],
            ['25th Percentile', f"${stats['percentile_25']:,.0f}"],
            ['75th Percentile', f"${stats['percentile_75']:,.0f}"],
            ['90th Percentile', f"${stats['percentile_90']:,.0f}"],
            ['', ''],
            ['Best Case', f"${stats['max_final']:,.0f}"],
            ['Worst Case', f"${stats['min_final']:,.0f}"],
            ['', ''],
            ['Median Gain', f"${stats['median_gain']:,.0f}"],
            ['Probability of Profit', f"{stats['probability_profit']:.1f}%"],
        ]
        
        table = ax5.table(cellText=table_data, cellLoc='left', loc='center',
                         colWidths=[0.6, 0.4])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)
        
        # Style the header row
        for i in range(2):
            table[(0, i)].set_facecolor('#4472C4')
            table[(0, i)].set_text_props(weight='bold', color='white')
        
        # Style alternating rows
        for i in range(1, len(table_data)):
            if i % 2 == 0:
                for j in range(2):
                    table[(i, j)].set_facecolor('#E7E6E6')
        
        ax5.set_title('Summary Statistics', fontsize=12, fontweight='bold', pad=20)
        
        plt.suptitle(f'Portfolio Simulation: {", ".join(self.tickers)} | {self.years} Years | {self.num_simulations:,} Simulations',
                    fontsize=16, fontweight='bold', y=0.995)
        
        return fig
    
    def print_summary(self):
        """Print a text summary of the simulation results."""
        stats = self.calculate_statistics()
        
        print("\n" + "="*70)
        print("MONTE CARLO PORTFOLIO SIMULATION SUMMARY".center(70))
        print("="*70)
        
        print(f"\n📋 Portfolio Configuration:")
        print(f"  Tickers: {', '.join(self.tickers)}")
        print(f"  Allocations: {', '.join([f'{a*100:.1f}%' for a in self.allocations])}")
        print(f"  Initial Investment: ${self.initial_investment:,.2f}")
        print(f"  Contribution: ${self.contribution_amount:,.2f} ({self.contribution_frequency})")
        print(f"  Time Horizon: {self.years} years")
        print(f"  Simulations: {self.num_simulations:,}")
        
        print(f"\n💰 Investment Summary:")
        print(f"  Total Contributed: ${stats['total_contributed']:,.2f}")
        
        print(f"\n📊 Projected Results (Year {self.years}):")
        print(f"  Median Value: ${stats['median_final']:,.2f}")
        print(f"  Mean Value: ${stats['mean_final']:,.2f}")
        print(f"  Median Gain: ${stats['median_gain']:,.2f} ({stats['median_gain']/stats['total_contributed']*100:.1f}%)")
        
        print(f"\n📈 Percentile Outcomes:")
        print(f"  90th Percentile: ${stats['percentile_90']:,.2f}")
        print(f"  75th Percentile: ${stats['percentile_75']:,.2f}")
        print(f"  50th Percentile (Median): ${stats['median_final']:,.2f}")
        print(f"  25th Percentile: ${stats['percentile_25']:,.2f}")
        print(f"  10th Percentile: ${stats['percentile_10']:,.2f}")
        
        print(f"\n🎯 Risk Metrics:")
        print(f"  Best Case: ${stats['max_final']:,.2f}")
        print(f"  Worst Case: ${stats['min_final']:,.2f}")
        print(f"  Standard Deviation: ${stats['std_final']:,.2f}")
        print(f"  Probability of Profit: {stats['probability_profit']:.1f}%")
        
        print("\n" + "="*70)


def run_default_simulation():
    """Run a default simulation with NVDA as an example."""
    print("\n" + "🚀 RUNNING DEFAULT SIMULATION WITH NVIDIA (NVDA)" + "\n")
    
    simulator = MonteCarloPortfolioSimulator(
        tickers=['NVDA'],
        allocations=[1.0],
        initial_investment=10000,
        contribution_amount=500,
        contribution_frequency='monthly',
        years=10,
        num_simulations=10000
    )
    
    simulator.generate_synthetic_data()
    simulator.calculate_returns_statistics()
    simulator.run_simulation()
    simulator.print_summary()
    
    fig = simulator.plot_simulations(num_paths_to_plot=100)
    plt.savefig('default_portfolio_simulation.png', dpi=150, bbox_inches='tight')
    print("\n✓ Visualization saved to 'default_portfolio_simulation.png'!")
    
    return simulator


if __name__ == "__main__":
    # Run default simulation
    default_sim = run_default_simulation()
    
    print("\n" + "="*70)
    print("\n📚 HOW TO USE THIS TOOL:")
    print("\nTo run your own simulation, use the following code:")
    print("""
    simulator = MonteCarloPortfolioSimulator(
        tickers=['AAPL', 'MSFT', 'GOOGL'],      # Your stock picks
        allocations=[0.4, 0.3, 0.3],            # Must sum to 1.0
        initial_investment=10000,                # Starting amount
        contribution_amount=500,                 # Regular contribution
        contribution_frequency='monthly',        # 'monthly', 'biweekly', or 'yearly'
        years=10,                                # Time horizon
        num_simulations=10000,                   # Number of simulations
        correlation=0.5                          # Correlation between stocks (0-1)
    )
    
    simulator.run_simulation()
    simulator.print_summary()
    fig = simulator.plot_simulations()
    plt.show()
    
    # For custom stocks not in the default list:
    custom_params = {
        'CUSTOM': {'mean_return': 0.15, 'volatility': 0.30}
    }
    simulator = MonteCarloPortfolioSimulator(
        tickers=['CUSTOM'],
        allocations=[1.0],
        custom_stock_params=custom_params,
        ...
    )
    
    # Available default stocks with realistic parameters:
    # NVDA, AAPL, MSFT, GOOGL, AMZN, TSLA (individual stocks)
    # SPY, VOO, VTI, QQQ (ETFs)
    """)
    print("\n" + "="*70)